import yfinance as yf
import pandas as pd
import numpy as np
from calculations import calculate_owner_earnings

def fetch_financial_data(ticker: str) -> dict:
    """
    Fetches financial data for a given ticker using yfinance.
    Returns a dictionary with keys required for DCF analysis.
    """
    try:
        stock = yf.Ticker(ticker)
        
        # Fetch all necessary data
        info = stock.info
        financials = stock.financials
        balance_sheet = stock.balance_sheet
        cashflow = stock.cashflow
        
        if financials.empty or cashflow.empty or balance_sheet.empty:
            raise ValueError(f"Insufficient data for {ticker}")

        # Extract key metrics (using most recent year)
        # Note: yfinance dataframes have dates as columns, sorted descending (newest first)
        
        # Income Statement
        net_income = financials.loc['Net Income'].iloc[0] if 'Net Income' in financials.index else 0
        if pd.isna(net_income): net_income = 0
        
        # Tax Rate approximation
        tax_provision = financials.loc['Tax Provision'].iloc[0] if 'Tax Provision' in financials.index else 0
        if pd.isna(tax_provision): tax_provision = 0
        
        pre_tax_income = financials.loc['Pretax Income'].iloc[0] if 'Pretax Income' in financials.index else 1 # Avoid div by zero
        if pd.isna(pre_tax_income) or pre_tax_income == 0: pre_tax_income = 1
        
        tax_rate = tax_provision / pre_tax_income if pre_tax_income != 0 else 0.21
        
        # Interest Expense (for Cost of Debt)
        interest_expense = financials.loc['Interest Expense'].iloc[0] if 'Interest Expense' in financials.index else 0
        # Some data sources use 'Interest Expense Non Operating'
        if interest_expense == 0 and 'Interest Expense Non Operating' in financials.index:
             interest_expense = financials.loc['Interest Expense Non Operating'].iloc[0]
        if pd.isna(interest_expense): interest_expense = 0
        interest_expense = abs(interest_expense) # Ensure positive value

        # EBIT (for ROIC)
        ebit = financials.loc['EBIT'].iloc[0] if 'EBIT' in financials.index else (net_income + tax_provision + interest_expense)
        if pd.isna(ebit): ebit = net_income + tax_provision + interest_expense

        # Cash Flow Statement
        # Depreciation & Amortization is often grouped or named differently
        depreciation = 0
        if 'Depreciation And Amortization' in cashflow.index:
             depreciation = cashflow.loc['Depreciation And Amortization'].iloc[0]
        elif 'Depreciation' in cashflow.index:
             depreciation = cashflow.loc['Depreciation'].iloc[0]
        
        # Capital Expenditures (usually negative in CF statement)
        capex = cashflow.loc['Capital Expenditure'].iloc[0] if 'Capital Expenditure' in cashflow.index else 0
        capex = abs(capex) # Treat as positive number for calculation logic

        # Balance Sheet
        total_debt = balance_sheet.loc['Total Debt'].iloc[0] if 'Total Debt' in balance_sheet.index else 0
        if pd.isna(total_debt): total_debt = 0
        
        stockholders_equity = balance_sheet.loc['Stockholders Equity'].iloc[0] if 'Stockholders Equity' in balance_sheet.index else 0
        if pd.isna(stockholders_equity): stockholders_equity = 0
        
        cash_and_equivalents = balance_sheet.loc['Cash And Cash Equivalents'].iloc[0] if 'Cash And Cash Equivalents' in balance_sheet.index else 0
        if pd.isna(cash_and_equivalents): cash_and_equivalents = 0
        
        # Market Data
        current_price = info.get('current_price', info.get('previousClose', 0))
        if current_price is None: current_price = 0
        
        shares_outstanding = info.get('sharesOutstanding', 0)
        if shares_outstanding is None: shares_outstanding = 0
        
        beta = info.get('beta', 1.0) # Default to 1.0 if missing
        if beta is None: beta = 1.0
        
        # Free Cash Flow (Simple)
        fcf = calculate_owner_earnings(net_income, depreciation, capex)

        return {
            'ticker': ticker,
            'current_price': current_price,
            'shares_outstanding': shares_outstanding,
            'beta': beta,
            'net_income': net_income,
            'depreciation': depreciation,
            'capex': capex,
            'tax_rate': tax_rate,
            'total_debt': total_debt,
            'stockholders_equity': stockholders_equity,
            'cash_and_equivalents': cash_and_equivalents,
            'free_cash_flow': fcf,
            'interest_expense': interest_expense,
            'ebit': ebit,
            'currency': info.get('currency', 'USD')
        }

    except Exception as e:
        print(f"Error fetching data for {ticker}: {e}")
        return None

def get_risk_free_rate() -> float:
    """
    Fetches the current 10-year Treasury yield.
    """
    try:
        tnx = yf.Ticker("^TNX")
        hist = tnx.history(period="1d")
        if not hist.empty:
            return hist['Close'].iloc[0] / 100.0 # Convert 4.5 to 0.045
        return 0.04 # Fallback to 4%
    except:
        return 0.04
