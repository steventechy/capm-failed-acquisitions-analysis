# -*- coding: utf-8 -*-
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Import the deals data from the main script
exec(open('successful_acquisitions_capm_analysis.py').read())

def get_stock_data(ticker, start_date, end_date):
    """Get stock data from Yahoo Finance"""
    try:
        stock = yf.Ticker(ticker)
        data = stock.history(start=start_date, end=end_date)
        return data
    except Exception as e:
        print(f"Error getting data for {ticker}: {e}")
        return None

def calculate_beta(stock_returns, market_returns):
    """Calculate beta using CAPM formula"""
    if len(stock_returns) < 30 or len(market_returns) < 30:
        return 1.0  # Default beta if insufficient data
    
    # Remove any NaN values
    valid_data = pd.DataFrame({
        'stock': stock_returns,
        'market': market_returns
    }).dropna()
    
    if len(valid_data) < 30:
        return 1.0
    
    # Calculate beta
    covariance = np.cov(valid_data['stock'], valid_data['market'])[0, 1]
    market_variance = np.var(valid_data['market'])
    
    if market_variance == 0:
        return 1.0
    
    beta = covariance / market_variance
    return beta

def get_risk_free_rate():
    """Get current 3-month Treasury rate as risk-free rate"""
    try:
        treasury = yf.Ticker("^IRX")  # 13-week Treasury
        current_rate = treasury.info.get('regularMarketPrice', 5.0) / 100
        return current_rate
    except:
        return 0.05  # Default 5% if can't fetch

def calculate_abnormal_return(stock_returns, market_returns, beta, risk_free_rate):
    """Calculate abnormal return using CAPM"""
    if len(stock_returns) == 0 or len(market_returns) == 0:
        return np.nan
    
    # Calculate expected return using CAPM
    market_return = np.mean(market_returns)
    expected_return = risk_free_rate + beta * (market_return - risk_free_rate)
    
    # Calculate actual return
    actual_return = np.mean(stock_returns)
    
    # Abnormal return
    abnormal_return = actual_return - expected_return
    
    return abnormal_return * 100  # Convert to percentage

def analyze_deal_announcement_capm(deal, windows, company_type='acquirer'):
    """Analyze CAPM for a single deal at announcement date"""
    results = {}
    
    # Use announcement date
    event_date = deal['announced_date']
    
    # Get the appropriate ticker based on company type
    if company_type == 'acquirer':
        ticker = deal['acq_ticker']
    else:  # target
        ticker = deal['target_ticker']
    
    # Skip if no ticker or date
    if not ticker or not event_date:
        return results
    
    # Convert date string to datetime
    try:
        event_dt = datetime.strptime(event_date, '%Y-%m-%d')
    except:
        return results
    
    # Get market data (S&P 500 and VTI)
    market_start = event_dt - timedelta(days=365)
    market_end = event_dt + timedelta(days=30)
    sp500_data = get_stock_data("^GSPC", market_start, market_end)
    vti_data = get_stock_data("VTI", market_start, market_end)
    
    if sp500_data is None or len(sp500_data) == 0:
        return results
    
    # Get stock data
    stock_data = get_stock_data(ticker, market_start, market_end)
    
    if stock_data is None or len(stock_data) == 0:
        return results
    
    # Calculate daily returns
    sp500_returns = sp500_data['Close'].pct_change().dropna()
    vti_returns = vti_data['Close'].pct_change().dropna() if vti_data is not None else sp500_returns
    stock_returns = stock_data['Close'].pct_change().dropna()
    
    # Calculate betas using 252 days before event
    pre_event_sp500 = sp500_returns[:252]
    pre_event_vti = vti_returns[:252]
    pre_event_stock = stock_returns[:252]
    
    sp500_beta = calculate_beta(pre_event_stock, pre_event_sp500)
    vti_beta = calculate_beta(pre_event_stock, pre_event_vti)
    
    # Get risk-free rate
    risk_free_rate = get_risk_free_rate()
    
    # Find event date in stock data
    event_idx = None
    for i, date in enumerate(stock_data.index):
        if date.date() >= event_dt.date():
            event_idx = i
            break
    
    if event_idx is None:
        return results
    
    # Calculate abnormal returns for each window
    for window in windows:
        window_name = f"{window}D" if window < 30 else f"{window//30}M"
        
        # Get returns for the window after event
        end_idx = min(event_idx + window, len(stock_returns))
        if end_idx <= event_idx:
            continue
            
        window_stock_returns = stock_returns[event_idx:end_idx]
        window_sp500_returns = sp500_returns[event_idx:end_idx]
        
        # Calculate abnormal return using S&P 500
        abnormal_return = calculate_abnormal_return(
            window_stock_returns, 
            window_sp500_returns, 
            sp500_beta, 
            risk_free_rate
        )
        
        results[f"bounce_{window_name}_abnormal"] = abnormal_return
        results[f"500_beta_{window_name}"] = sp500_beta
        results[f"vti_beta_{window_name}"] = vti_beta
    
    return results

def main():
    """Main function to analyze all deals at announcement dates"""
    print("Starting CAPM analysis for successful acquisitions (ANNOUNCEMENT DATES)...")
    
    # Define windows (in trading days) - matching the first image format
    windows = [1, 3, 7, 30, 90, 180]  # 1D, 3D, 7D, 1M, 3M, 6M
    
    # Initialize results list
    all_results = []
    
    # Analyze each deal
    for i, deal in enumerate(deals):
        print(f"Processing deal {i+1}/{len(deals)}: {deal['acquirer']} -> {deal['target']}")
        
        # Analyze ACQUIRER if it has a ticker
        if deal['acq_ticker']:
            print(f"  Analyzing acquirer: {deal['acquirer']} ({deal['acq_ticker']})")
            
            # Initialize acquirer result row
            acquirer_row = {
                'Stock Ticker': deal['acq_ticker'],
                'Company': deal['acquirer'],
                'Role': 'Acquirer',
                'Deal': f"{deal['acquirer']} → {deal['target']}",
                'Announced Date': deal['announced_date'],
                'Closed Date': deal['closed_date'],
                'Deal Value': deal['value'],
                'Reason': deal['reason']
            }
            
            # Analyze announcement event for acquirer
            results = analyze_deal_announcement_capm(deal, windows, 'acquirer')
            acquirer_row.update(results)
            
            all_results.append(acquirer_row)
        
        # Analyze TARGET if it has a ticker
        if deal['target_ticker']:
            print(f"  Analyzing target: {deal['target']} ({deal['target_ticker']})")
            
            # Initialize target result row
            target_row = {
                'Stock Ticker': deal['target_ticker'],
                'Company': deal['target'],
                'Role': 'Target',
                'Deal': f"{deal['acquirer']} → {deal['target']}",
                'Announced Date': deal['announced_date'],
                'Closed Date': deal['closed_date'],
                'Deal Value': deal['value'],
                'Reason': deal['reason']
            }
            
            # Analyze announcement event for target
            results = analyze_deal_announcement_capm(deal, windows, 'target')
            target_row.update(results)
            
            all_results.append(target_row)
    
    # Create DataFrame
    df = pd.DataFrame(all_results)
    
    # Define the column order to match the first image format
    base_columns = ['Deal Value', 'Reason', 'Stock Ticker']
    
    # Add the metric columns for each time window
    metric_columns = []
    for window in windows:
        window_name = f"{window}D" if window < 30 else f"{window//30}M"
        metric_columns.extend([
            f'bounce_{window_name}_abnormal',
            f'500_beta_{window_name}',
            f'vti_beta_{window_name}'
        ])
    
    # Combine all columns
    column_order = base_columns + metric_columns
    
    # Filter to only include columns that exist in the dataframe
    available_columns = [col for col in column_order if col in df.columns]
    df = df[available_columns]
    
    # Save to Excel
    filename = "Successful_MA_Announcement_Date_Analysis.xlsx"
    df.to_excel(filename, index=False, sheet_name='Announcement CAPM Analysis')
    
    print(f"\nAnalysis complete! Results saved to {filename}")
    print(f"Total deals analyzed: {len(df)}")
    
    # Print summary statistics
    print("\nSummary Statistics (Announcement Dates):")
    print("=" * 50)
    
    print("\nAbnormal Returns by Time Window:")
    for window in windows:
        window_name = f"{window}D" if window < 30 else f"{window//30}M"
        col = f"bounce_{window_name}_abnormal"
        if col in df.columns:
            mean_ar = df[col].mean()
            std_ar = df[col].std()
            print(f"  {window_name}: Mean = {mean_ar:.2f}%, Std = {std_ar:.2f}%")
    
    return df

if __name__ == "__main__":
    main() 