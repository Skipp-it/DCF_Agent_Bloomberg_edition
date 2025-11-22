from dcf_tool import get_valuation
import json

def main():
    ticker = "GOOGL"
    print(f"--- Running DCF Agent Tool for {ticker} ---")
    
    result = get_valuation(ticker)
    
    print(json.dumps(result, indent=4))
    
    print("\n--- Analysis ---")
    if "error" in result:
        print(result["error"])
    else:
        print(f"The intrinsic value of {ticker} is ${result['intrinsic_value']}, compared to current price ${result['current_price']}.")
        print(f"This represents a Margin of Safety of {result['margin_of_safety']}.")
        print(f"Recommendation: {result['recommendation']}")
        print(f"Bloomberg-Level Insight: The market is pricing in growth of {result['advanced_metrics']['implied_growth_rate']}, while our Monte Carlo simulation suggests a value range of ${result['advanced_metrics']['monte_carlo_5th_percentile']} - ${result['advanced_metrics']['monte_carlo_95th_percentile']}.")

if __name__ == "__main__":
    main()
