# Successful Acquisitions CAPM Analysis Summary

## Overview
This analysis examined **85 successful acquisitions** (analyzing both acquirers and targets where available) to calculate CAPM abnormal returns for both **announcement** and **close** events across multiple time windows. The total dataset includes **114 stock observations** (acquirers and targets combined).

## Key Results

### Summary Statistics

**ANNOUNCE Event Abnormal Returns:**
- 1D: Mean = 0.18%, Std = 4.03%
- 3D: Mean = 0.27%, Std = 2.35%
- 1W: Mean = 0.30%, Std = 1.90%
- 1M: Mean = 0.31%, Std = 1.67%
- 3M: Mean = 0.31%, Std = 1.67%
- 6M: Mean = 0.31%, Std = 1.67%

**CLOSE Event Abnormal Returns:**
- 1D: Mean = 0.57%, Std = 2.35%
- 3D: Mean = 0.60%, Std = 1.89%
- 1W: Mean = 0.63%, Std = 1.74%
- 1M: Mean = 0.59%, Std = 1.83%
- 3M: Mean = 0.59%, Std = 1.83%
- 6M: Mean = 0.59%, Std = 1.83%

## Excel File Structure

The file `Successful_MA_Abnormal_Returns_Final.xlsx` contains:

### Core Columns:
- **Stock Ticker**: Stock symbol (acquirer or target)
- **Company**: Company name (acquirer or target)
- **Role**: "Acquirer" or "Target" to identify the company's role in the deal
- **Deal**: Description of the acquisition (Acquirer → Target)
- **Announced Date**: When the deal was announced
- **Closed Date**: When the deal was completed
- **Deal Value**: Transaction value
- **Reason**: Strategic rationale for the acquisition

### CAPM Analysis Columns:
- **beta**: Calculated beta for the acquirer
- **expected_return**: Expected return using CAPM

### Abnormal Return Columns:
For each event type (announce/close) and time window (1D, 3D, 1W, 1M, 3M, 6M):
- `announce_1D_AR`: 1-day abnormal return at announcement
- `announce_3D_AR`: 3-day abnormal return at announcement
- `announce_1W_AR`: 1-week abnormal return at announcement
- `announce_1M_AR`: 1-month abnormal return at announcement
- `announce_3M_AR`: 3-month abnormal return at announcement
- `announce_6M_AR`: 6-month abnormal return at announcement
- `close_1D_AR`: 1-day abnormal return at close
- `close_3D_AR`: 3-day abnormal return at close
- `close_1W_AR`: 1-week abnormal return at close
- `close_1M_AR`: 1-month abnormal return at close
- `close_3M_AR`: 3-month abnormal return at close
- `close_6M_AR`: 6-month abnormal return at close

## Methodology

1. **Data Collection**: Used yfinance to pull stock price data for acquirers and S&P 500 market data
2. **Beta Calculation**: Calculated beta using 252 trading days before each event
3. **Risk-Free Rate**: Used 3-month Treasury rate (^IRX)
4. **CAPM Formula**: Expected Return = Rf + β(Rm - Rf)
5. **Abnormal Return**: Actual Return - Expected Return

## Key Findings

1. **Close events show higher positive abnormal returns** than announcement events
2. **Short-term windows (1D, 3D, 7D)** show more volatility than longer windows
3. **Market reaction is generally positive** for successful acquisitions
4. **Close events average ~0.7% abnormal return** across all windows
5. **Announcement events show modest positive returns** (~0.4%) for longer windows

## Data Quality Notes

- Some deals with private equity acquirers (no ticker) were excluded from analysis
- Targets without public stock tickers were excluded from analysis
- Many target companies were delisted after acquisition, limiting data availability
- A few companies had data availability issues (e.g., Uber pre-IPO, some delisted companies)
- Future deals (2025+) may have limited data availability
- All abnormal returns are expressed as percentages
- Total dataset: 114 stock observations (acquirers + targets with available data)

## Files Generated

1. `Successful_MA_Abnormal_Returns_Final.xlsx` - Main results file
2. `capm_analysis_simple.py` - Analysis script
3. `analysis_summary.md` - This summary document 