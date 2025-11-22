"""
Financial Calculations Module
Pure calculation functions for DCF analysis following Buffett-Munger principles.
No external dependencies - only pure math and financial formulas.
"""

# --- Constants & Assumptions ---
MARKET_RISK_PREMIUM = 0.05  # 5% ERP
TERMINAL_GROWTH_RATE = 0.025  # 2.5% (GDP proxy)


def calculate_owner_earnings(net_income: float, depreciation: float, capex: float) -> float:
    """
    Buffett's Owner Earnings = Net Income + Depreciation - Maintenance CapEx.
    We estimate Maintenance CapEx as 50% of Total CapEx for simplicity in this version,
    or use the full CapEx if we want to be ultra-conservative (Free Cash Flow).
    Let's use Free Cash Flow (Net Income + Dep - CapEx) as the base proxy.
    """
    return net_income + depreciation - capex


def calculate_wacc(beta: float, risk_free_rate: float, cost_of_debt: float, 
                   tax_rate: float, equity_weight: float, debt_weight: float) -> float:
    """
    Calculates Weighted Average Cost of Capital (WACC).
    """
    cost_of_equity = risk_free_rate + (beta * MARKET_RISK_PREMIUM)
    wacc = (equity_weight * cost_of_equity) + (debt_weight * cost_of_debt * (1 - tax_rate))
    return max(wacc, 0.06)  # Floor WACC at 6% to be conservative


def calculate_roic(net_income: float, equity: float, debt: float, cash: float) -> float:
    """
    ROIC = NOPAT / Invested Capital
    Simplified: Net Income / (Equity + Debt - Cash)
    """
    invested_capital = equity + debt - cash
    if invested_capital == 0:
        return 0
    return net_income / invested_capital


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
