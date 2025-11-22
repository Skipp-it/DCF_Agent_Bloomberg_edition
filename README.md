# Buffett-Munger DCF Agent

A Bloomberg-level Discounted Cash Flow (DCF) valuation tool following Warren Buffett and Charlie Munger's investment principles.

## Features

- **Owner Earnings Calculation**: Uses Buffett's Owner Earnings formula (Net Income + Depreciation - CapEx)
- **2-Stage DCF Model**: 
  - Stage 1: 5 years of high growth
  - Stage 2: 5 years of fading growth (linear fade to terminal)
  - Terminal Value: Perpetual growth at 2.5%
- **Advanced Metrics**:
  - WACC (Weighted Average Cost of Capital) with dynamic calculation
  - ROIC (Return on Invested Capital)
  - Reverse DCF (implied growth rate)
  - Monte Carlo Simulation (10,000 iterations)
- **Margin of Safety**: Conservative valuation approach
- **Real-time Data**: Powered by Yahoo Finance via `yfinance`

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/buffett-munger-dcf-agent.git
cd buffett-munger-dcf-agent
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

```python
from dcf_tool import get_valuation

# Get valuation for a stock
result = get_valuation("AAPL")
print(result)
```

### Example Output

```json
{
    "ticker": "GOOGL",
    "current_price": 299.66,
    "intrinsic_value": 184.83,
    "margin_of_safety": "-62.1%",
    "recommendation": "SELL",
    "methodology": {
        "model": "2-Stage DCF (5y High Growth -> 5y Fade -> Terminal)",
        "wacc": "9.4%",
        "risk_free_rate": "4.1%",
        "base_growth_rate": "5.0%"
    },
    "advanced_metrics": {
        "roic": "30.6%",
        "implied_growth_rate": "5.8%",
        "monte_carlo_5th_percentile": 138.24,
        "monte_carlo_95th_percentile": 258.28,
        "monte_carlo_mean": 189.8
    }
}
```

## Project Structure

```
.
├── calculations.py      # Pure financial calculation functions
├── data_provider.py     # Yahoo Finance data fetching
├── dcf_tool.py         # DCF modeling and valuation logic
├── test_agent_usage.py # Example usage
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Methodology

### Owner Earnings
Following Buffett's definition:
```
Owner Earnings = Net Income + Depreciation - Capital Expenditures
```

### WACC Calculation
```
WACC = (E/V × Cost of Equity) + (D/V × Cost of Debt × (1 - Tax Rate))
Cost of Equity = Risk-Free Rate + (Beta × Market Risk Premium)
```

### Intrinsic Value
2-stage DCF with:
- **High Growth Phase**: 5 years at base growth rate
- **Fade Phase**: 5 years linearly fading to terminal growth
- **Terminal Growth**: 2.5% perpetual growth (GDP proxy)

### Margin of Safety
```
Margin of Safety = (Intrinsic Value - Current Price) / Intrinsic Value
```

**Recommendations**:
- **BUY**: Margin of Safety > 30%
- **HOLD**: -10% ≤ Margin of Safety ≤ 30%
- **SELL**: Margin of Safety < -10%

## Dependencies

- `numpy`: Numerical computations and Monte Carlo simulation
- `yfinance`: Real-time financial data from Yahoo Finance
- `pandas`: Data manipulation

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License

## Disclaimer

This tool is for educational and research purposes only. It should not be considered as financial advice. Always do your own research and consult with a qualified financial advisor before making investment decisions.

## Acknowledgments

- Warren Buffett and Charlie Munger for their timeless investment principles
- Yahoo Finance for providing free financial data
