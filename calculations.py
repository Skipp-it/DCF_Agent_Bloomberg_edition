"""
Financial Calculations Module
Pure calculation functions for DCF analysis following Buffett-Munger principles.
No external dependencies - only pure math and financial formulas.
"""

# --- Constants & Assumptions ---
MARKET_RISK_PREMIUM = 0.05  # 5% ERP
TERMINAL_GROWTH_RATE = 0.025  # 2.5% (GDP proxy)


def calculate_owner_earnings(net_income: float, depreciation: float, capex: float, maintenance_capex_ratio: float = 1.0) -> float:
    """
    Buffett's Owner Earnings = Net Income + Depreciation - Maintenance CapEx.
    Maintenance CapEx is estimated as Total CapEx * maintenance_capex_ratio.
    Default ratio is 1.0 (100% of CapEx), which equals Free Cash Flow (conservative).
    """
    return net_income + depreciation - (capex * maintenance_capex_ratio)


def calculate_wacc(beta: float, risk_free_rate: float, cost_of_debt: float, 
                   tax_rate: float, equity_weight: float, debt_weight: float) -> float:
    """
    Calculates Weighted Average Cost of Capital (WACC).
    """
    cost_of_equity = risk_free_rate + (beta * MARKET_RISK_PREMIUM)
    wacc = (equity_weight * cost_of_equity) + (debt_weight * cost_of_debt * (1 - tax_rate))
    return max(wacc, 0.06)  # Floor WACC at 6% to be conservative


def calculate_roic(ebit: float, tax_rate: float, equity: float, debt: float, cash: float) -> float:
    """
    ROIC = NOPAT / Invested Capital
    NOPAT = EBIT * (1 - Tax Rate)
    Invested Capital = Equity + Debt - Cash
    """
    nopat = ebit * (1 - tax_rate)
    invested_capital = equity + debt - cash
    if invested_capital == 0:
        return 0
    return nopat / invested_capital


def calculate_reverse_dcf(current_price: float, fcf_per_share: float, wacc: float) -> float:
    """
    Solves for the implied growth rate that justifies the current price.
    Simplified single-stage for speed: Price = FCF / (WACC - g)
    => Price * (WACC - g) = FCF
    => Price * WACC - Price * g = FCF
    => Price * WACC - FCF = Price * g
    => g = (Price * WACC - FCF) / Price
    => g = WACC - (FCF / Price)
    """
    if current_price == 0:
        return 0
    return wacc - (fcf_per_share / current_price)
