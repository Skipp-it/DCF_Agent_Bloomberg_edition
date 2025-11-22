from dcf_tool import get_valuation

print("--- Verifying DCF Improvements ---")

# 1. Test Default (Ratio = 1.0)
print("\n1. Testing Default (Maintenance CapEx Ratio = 1.0)")
result_default = get_valuation("AAPL")
print(f"Result Keys: {result_default.keys()}")
if 'error' in result_default:
    print(f"Error: {result_default['error']}")
else:
    print(f"Intrinsic Value: ${result_default['intrinsic_value']}")
    print(f"ROIC: {result_default['advanced_metrics']['roic']}")
    print(f"WACC: {result_default['methodology']['wacc']}")
    # Debug prints (we need to inspect the function internals or return more data to debug properly)
    # For now, let's assume the error is in the calculation.


# 2. Test Custom Ratio (Ratio = 0.5)
print("\n2. Testing Custom (Maintenance CapEx Ratio = 0.5)")
# Should result in higher Owner Earnings -> Higher Intrinsic Value
result_custom = get_valuation("AAPL", maintenance_capex_ratio=0.5)
print(f"Intrinsic Value: ${result_custom['intrinsic_value']}")

# Verification Logic
val_default = result_default['intrinsic_value']
val_custom = result_custom['intrinsic_value']

if val_custom > val_default:
    print(f"\nSUCCESS: Intrinsic value increased as expected (${val_default} -> ${val_custom}) when reducing Maintenance CapEx.")
else:
    print(f"\nFAILURE: Intrinsic value did not increase (${val_default} -> ${val_custom}).")

print("\n--- Verification Complete ---")
