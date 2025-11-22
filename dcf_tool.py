import numpy as np
from data_provider import fetch_financial_data, get_risk_free_rate
from calculations import (
    calculate_wacc, 
    calculate_roic, 
    calculate_reverse_dcf,
    calculate_owner_earnings,
    TERMINAL_GROWTH_RATE
)

# --- Constants & Assumptions ---
FORECAST_YEARS = 10

def calculate_intrinsic_value(fcf: float, growth_rate: float, wacc: float, shares: int) -> float:
    """
    Calculates Intrinsic Value per share using a 2-stage DCF model.
    Stage 1: 5 years of high growth.
    Stage 2: 5 years of fading growth (linear fade to terminal).
    Terminal Value: Perpetual growth.
    """
    future_cash_flows = []
    current_fcf = fcf
    
    # Stage 1: High Growth (Years 1-5)
    for _ in range(5):
        current_fcf *= (1 + growth_rate)
        future_cash_flows.append(current_fcf)
        
    # Stage 2: Fade to Terminal (Years 6-10)
    step = (growth_rate - TERMINAL_GROWTH_RATE) / 5
    current_growth = growth_rate
    for _ in range(5):
        current_growth -= step
        current_fcf *= (1 + current_growth)
        future_cash_flows.append(current_fcf)
        
    # Discount Cash Flows
    discounted_cf = 0
    for i, cf in enumerate(future_cash_flows):
        discounted_cf += cf / ((1 + wacc) ** (i + 1))
        
    # Terminal Value
    terminal_value = (future_cash_flows[-1] * (1 + TERMINAL_GROWTH_RATE)) / (wacc - TERMINAL_GROWTH_RATE)
    discounted_tv = terminal_value / ((1 + wacc) ** 10)
    
    total_value = discounted_cf + discounted_tv
    return total_value / shares

def monte_carlo_simulation(fcf: float, base_growth: float, base_wacc: float, shares: int, iterations: int = 10000) -> dict:
    """
    Runs a Monte Carlo simulation on the DCF model.
    Varies: Growth Rate (+/- 2%), WACC (+/- 1%).
    """
    values = []
    
    growth_dist = np.random.normal(base_growth, 0.02, iterations) # Std dev 2%
    wacc_dist = np.random.normal(base_wacc, 0.01, iterations) # Std dev 1%
    
    for g, w in zip(growth_dist, wacc_dist):
        # Sanity checks for random values
        w = max(w, 0.04) # WACC floor
        g = min(g, 0.20) # Growth cap
        
        val = calculate_intrinsic_value(fcf, g, w, shares)
        values.append(val)
        
    return {
        'mean': np.mean(values),
        'std_dev': np.std(values),
        '5th_percentile': np.percentile(values, 5),
        '95th_percentile': np.percentile(values, 95)
    }



def get_valuation(ticker: str, maintenance_capex_ratio: float = 1.0) -> dict:
    """
    Main entry point for the agent tool.
    maintenance_capex_ratio: Portion of CapEx considered 'Maintenance' (default 1.0 = 100%).
    """
    data = fetch_financial_data(ticker)
    if not data:
        return {"error": f"Could not fetch data for {ticker}"}
    
    # Inputs
    rf_rate = get_risk_free_rate()
    market_cap = data['current_price'] * data['shares_outstanding']
    total_capital = market_cap + data['total_debt']
    equity_weight = market_cap / total_capital if total_capital > 0 else 1.0
    debt_weight = data['total_debt'] / total_capital if total_capital > 0 else 0.0
    
    # Assumptions
    # Calculate Cost of Debt dynamically
    if data['total_debt'] > 0:
        cost_of_debt = data['interest_expense'] / data['total_debt']
        # Sanity check: Cost of debt shouldn't be lower than risk-free rate usually, 
        # but can happen if interest is capitalized or low rate debt. 
        # Let's cap it at a reasonable spread if it seems too low (e.g. < 1%)
        if cost_of_debt < 0.01: 
             cost_of_debt = rf_rate + 0.015 # Fallback to RF + 1.5%
    else:
        cost_of_debt = 0.0 # No debt
    
    wacc = calculate_wacc(data['beta'], rf_rate, cost_of_debt, data['tax_rate'], equity_weight, debt_weight)
    
    # Growth assumption: Use a conservative 5% or analyst estimates if we had them.
    # For this tool, we'll default to 5% base case.
    base_growth_rate = 0.05
    
    # Recalculate Owner Earnings with the specific ratio
    # Note: data['free_cash_flow'] currently uses default ratio 1.0 from data_provider.
    # We recalculate here to respect the user input.
    owner_earnings = calculate_owner_earnings(data['net_income'], data['depreciation'], data['capex'], maintenance_capex_ratio)
    
    # 1. Base Case DCF
    intrinsic_value = calculate_intrinsic_value(owner_earnings, base_growth_rate, wacc, data['shares_outstanding'])
    
    # 2. Margin of Safety
    margin_of_safety = (intrinsic_value - data['current_price']) / intrinsic_value
    
    # 3. Advanced Metrics
    roic = calculate_roic(data['ebit'], data['tax_rate'], data['stockholders_equity'], data['total_debt'], data['cash_and_equivalents'])
    
    fcf_per_share = data['free_cash_flow'] / data['shares_outstanding']
    implied_growth = calculate_reverse_dcf(data['current_price'], fcf_per_share, wacc)
    
    # 4. Monte Carlo
    mc_results = monte_carlo_simulation(owner_earnings, base_growth_rate, wacc, data['shares_outstanding'])
    
    # Recommendation
    rec = "HOLD"
    if margin_of_safety > 0.30: rec = "BUY" # 30% MOS
    elif margin_of_safety < -0.10: rec = "SELL"
    
    return {
        "ticker": ticker,
        "current_price": round(data['current_price'], 2),
        "intrinsic_value": round(intrinsic_value, 2),
        "margin_of_safety": f"{margin_of_safety:.1%}",
        "recommendation": rec,
        "methodology": {
            "model": "2-Stage DCF (5y High Growth -> 5y Fade -> Terminal)",
            "wacc": f"{wacc:.1%}",
            "risk_free_rate": f"{rf_rate:.1%}",
            "base_growth_rate": f"{base_growth_rate:.1%}"
        },
        "advanced_metrics": {
            "roic": f"{roic:.1%}",
            "implied_growth_rate": f"{implied_growth:.1%}",
            "monte_carlo_5th_percentile": round(mc_results['5th_percentile'], 2),
            "monte_carlo_95th_percentile": round(mc_results['95th_percentile'], 2),
            "monte_carlo_mean": round(mc_results['mean'], 2)
        },
        "data_source": "Yahoo Finance"
    }
