# -*- coding: utf-8 -*-
import pandas as pd

# Import the deals data from the main script
exec(open('successful_acquisitions_capm_analysis.py').read())

print("Analyzing missing tickers in deals data...")
print("=" * 60)

missing_acq_tickers = []
missing_target_tickers = []
missing_both = []
complete_deals = []

for i, deal in enumerate(deals):
    has_acq_ticker = deal['acq_ticker'] is not None
    has_target_ticker = deal['target_ticker'] is not None
    
    if not has_acq_ticker and not has_target_ticker:
        missing_both.append((i+1, deal))
    elif not has_acq_ticker:
        missing_acq_tickers.append((i+1, deal))
    elif not has_target_ticker:
        missing_target_tickers.append((i+1, deal))
    else:
        complete_deals.append((i+1, deal))

print(f"Total deals: {len(deals)}")
print(f"Complete deals (both tickers): {len(complete_deals)}")
print(f"Missing acquirer ticker only: {len(missing_acq_tickers)}")
print(f"Missing target ticker only: {len(missing_target_tickers)}")
print(f"Missing both tickers: {len(missing_both)}")
print()

print("DEALS MISSING ACQUIRER TICKER:")
print("-" * 40)
for i, deal in missing_acq_tickers:
    print(f"{i:3d}. {deal['acquirer']} -> {deal['target']} (Target: {deal['target_ticker']})")

print()
print("DEALS MISSING TARGET TICKER:")
print("-" * 40)
for i, deal in missing_target_tickers:
    print(f"{i:3d}. {deal['acquirer']} ({deal['acq_ticker']}) -> {deal['target']}")

print()
print("DEALS MISSING BOTH TICKERS:")
print("-" * 40)
for i, deal in missing_both:
    print(f"{i:3d}. {deal['acquirer']} -> {deal['target']}")

print()
print("COMPLETE DEALS:")
print("-" * 40)
for i, deal in complete_deals:
    print(f"{i:3d}. {deal['acquirer']} ({deal['acq_ticker']}) -> {deal['target']} ({deal['target_ticker']})") 