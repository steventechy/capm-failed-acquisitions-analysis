import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

def get_stock_data(ticker, start_date, end_date):
    """Get stock data for a given ticker and date range"""
    try:
        stock = yf.Ticker(ticker)
        data = stock.history(start=start_date, end=end_date)
        return data
    except:
        return None

def calculate_beta(stock_returns, market_returns):
    """Calculate beta using CAPM formula"""
    if len(stock_returns) < 30 or len(market_returns) < 30:
        return 1.0
    
    valid_data = pd.DataFrame({
        'stock': stock_returns,
        'market': market_returns
    }).dropna()
    
    if len(valid_data) < 30:
        return 1.0
    
    covariance = np.cov(valid_data['stock'], valid_data['market'])[0, 1]
    market_variance = np.var(valid_data['market'])
    
    if market_variance == 0:
        return 1.0
    
    beta = covariance / market_variance
    return beta

def get_risk_free_rate():
    """Get current 3-month Treasury rate as risk-free rate"""
    try:
        treasury = yf.Ticker("^IRX")
        current_rate = treasury.info.get('regularMarketPrice', 5.0) / 100
        return current_rate
    except:
        return 0.05

def calculate_abnormal_return(stock_returns, market_returns, beta, risk_free_rate):
    """Calculate abnormal return using CAPM"""
    if len(stock_returns) == 0 or len(market_returns) == 0:
        return np.nan
    
    market_return = np.mean(market_returns)
    expected_return = risk_free_rate + beta * (market_return - risk_free_rate)
    actual_return = np.mean(stock_returns)
    abnormal_return = actual_return - expected_return
    
    return abnormal_return * 100

def analyze_deal_capm(deal, event_type, windows):
    """Analyze CAPM for a single deal at a specific event"""
    results = {}
    
    if event_type == 'announce':
        event_date = deal['announced_date']
    else:
        event_date = deal['closed_date']
    
    if not deal['acq_ticker'] or not event_date:
        return results
    
    try:
        event_dt = datetime.strptime(event_date, '%Y-%m-%d')
    except:
        return results
    
    # Get market data (S&P 500)
    market_start = event_dt - timedelta(days=365)
    market_end = event_dt + timedelta(days=30)
    market_data = get_stock_data("^GSPC", market_start, market_end)
    
    if market_data is None or len(market_data) == 0:
        return results
    
    # Get stock data
    stock_data = get_stock_data(deal['acq_ticker'], market_start, market_end)
    
    if stock_data is None or len(stock_data) == 0:
        return results
    
    # Calculate daily returns
    market_returns = market_data['Close'].pct_change().dropna()
    stock_returns = stock_data['Close'].pct_change().dropna()
    
    # Calculate beta using 252 days before event
    pre_event_market = market_returns[:252]
    pre_event_stock = stock_returns[:252]
    beta = calculate_beta(pre_event_stock, pre_event_market)
    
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
        if window == 1:
            window_name = "1D"
        elif window == 3:
            window_name = "3D"
        elif window == 7:
            window_name = "1W"
        elif window == 21:
            window_name = "1M"
        elif window == 63:
            window_name = "3M"
        elif window == 126:
            window_name = "6M"
        
        end_idx = min(event_idx + window, len(stock_returns))
        if end_idx <= event_idx:
            continue
            
        window_stock_returns = stock_returns[event_idx:end_idx]
        window_market_returns = market_returns[event_idx:end_idx]
        
        abnormal_return = calculate_abnormal_return(
            window_stock_returns, 
            window_market_returns, 
            beta, 
            risk_free_rate
        )
        
        results[f"{event_type}_{window_name}_AR"] = abnormal_return
    
    results['beta'] = beta
    results['expected_return'] = risk_free_rate + beta * (np.mean(market_returns) - risk_free_rate)
    
    return results

# Complete deals data
deals = [
    {
        "acquirer": "IBM", "acq_ticker": "IBM",
        "target": "HashiCorp", "target_ticker": "HCP",
        "announced_date": "2024-04-24",
        "closed_date": "2025-02-27",
        "value": "6.4B",
        "reason": "Strengthen hybrid-cloud and AI infrastructure offerings; cleared by UK regulator and FTC quietly"
    },
    {
        "acquirer": "Thoma Bravo", "acq_ticker": None,
        "target": "Darktrace", "target_ticker": "DARK",
        "announced_date": "2024-04-26",
        "closed_date": "2024-10-01",
        "value": "5.3B",
        "reason": "Privatize platform under PE control; no regulatory hurdles"
    },
    {
        "acquirer": "Bain Capital", "acq_ticker": None,
        "target": "Envestnet", "target_ticker": "ENV",
        "announced_date": "2024-07-11",
        "closed_date": "2024-11-25",
        "value": "4.5B",
        "reason": "Take-private LBO to optimize wealth-tech strategy"
    },
    {
        "acquirer": "AMD", "acq_ticker": "AMD",
        "target": "ZT Systems", "target_ticker": None,
        "announced_date": "2024-08-19",
        "closed_date": "2025-03-31",
        "value": "4.9B",
        "reason": "Expand AI data-center systems; EC approved; manufacturing sold to Sanmina"
    },
    {
        "acquirer": "Vertex Pharmaceuticals", "acq_ticker": "VRTX",
        "target": "Alpine Immune Sciences", "target_ticker": "ALPN",
        "announced_date": "2024-04-10",
        "closed_date": "2024-06-30",
        "value": "4.9B",
        "reason": "Broaden kidney and immunology pipeline"
    },
    {
        "acquirer": "Gilead Sciences", "acq_ticker": "GILD",
        "target": "CymaBay Therapeutics", "target_ticker": "CBAY",
        "announced_date": "2024-02-12",
        "closed_date": "2024-03-22",
        "value": "4.3B",
        "reason": "Add PBC liver-disease treatment; FDA priority review in August 2024"
    },
    {
        "acquirer": "Johnson & Johnson", "acq_ticker": "JNJ",
        "target": "Shockwave Medical", "target_ticker": "SWAV",
        "announced_date": "2024-04-05",
        "closed_date": "2024-05-31",
        "value": "13.1B",
        "reason": "Expand cardiovascular-tech portfolio; cleared by Germany's FCO"
    },
    {
        "acquirer": "Home Depot", "acq_ticker": "HD",
        "target": "SRS Distribution", "target_ticker": None,
        "announced_date": "2024-03-28",
        "closed_date": "2024-06-18",
        "value": "18.25B",
        "reason": "Gain specialty professional building supply distribution"
    },
    {
        "acquirer": "Microsoft", "acq_ticker": "MSFT",
        "target": "Nuance Communications", "target_ticker": "NUAN",
        "announced_date": "2021-04-12",
        "closed_date": "2022-03-04",
        "value": "19.7B",
        "reason": "Expand healthcare AI and voice recognition capabilities"
    },
    {
        "acquirer": "Salesforce", "acq_ticker": "CRM",
        "target": "Slack Technologies", "target_ticker": "WORK",
        "announced_date": "2020-12-01",
        "closed_date": "2021-07-21",
        "value": "27.7B",
        "reason": "Enhance Salesforce ecosystem with communication and collaboration tools"
    },
    {
        "acquirer": "NVIDIA", "acq_ticker": "NVDA",
        "target": "Mellanox Technologies", "target_ticker": "MLNX",
        "announced_date": "2019-03-11",
        "closed_date": "2020-04-27",
        "value": "6.9B",
        "reason": "Boost data center and high-performance computing capabilities"
    },
    {
        "acquirer": "Broadcom", "acq_ticker": "AVGO",
        "target": "VMware", "target_ticker": "VMW",
        "announced_date": "2022-05-26",
        "closed_date": "2023-11-22",
        "value": "69B",
        "reason": "Transform Broadcom into diversified infrastructure software giant"
    },
    {
        "acquirer": "Adobe", "acq_ticker": "ADBE",
        "target": "Frame.io", "target_ticker": None,
        "announced_date": "2021-08-19",
        "closed_date": "2021-10-07",
        "value": "1.275B",
        "reason": "Add cloud video collaboration to Creative Cloud suite"
    },
    {
        "acquirer": "Intuit", "acq_ticker": "INTU",
        "target": "Mailchimp", "target_ticker": None,
        "announced_date": "2021-09-13",
        "closed_date": "2022-11-01",
        "value": "12B",
        "reason": "Expand small business marketing and CRM services"
    },
    {
        "acquirer": "Visa", "acq_ticker": "V",
        "target": "Tink", "target_ticker": None,
        "announced_date": "2021-06-24",
        "closed_date": "2022-03-10",
        "value": "2.1B",
        "reason": "Broaden open banking services and API reach in Europe"
    },
    {
        "acquirer": "Paypal", "acq_ticker": "PYPL",
        "target": "Honey Science Corp.", "target_ticker": None,
        "announced_date": "2019-11-20",
        "closed_date": "2020-01-06",
        "value": "4B",
        "reason": "Add deal-finding and shopping tools to drive user engagement"
    },
    {
        "acquirer": "Cisco", "acq_ticker": "CSCO",
        "target": "Splunk", "target_ticker": "SPLK",
        "announced_date": "2023-09-21",
        "closed_date": "2024-03-18",
        "value": "28B",
        "reason": "Enhance cybersecurity, observability, and AI data analytics capabilities"
    },
    {
        "acquirer": "Oracle", "acq_ticker": "ORCL",
        "target": "Aconex", "target_ticker": "ACX.AX",
        "announced_date": "2017-12-17",
        "closed_date": "2018-03-29",
        "value": "1.2B",
        "reason": "Expand cloud-based construction project management solutions"
    },
    {
        "acquirer": "Shopify", "acq_ticker": "SHOP",
        "target": "Deliverr", "target_ticker": None,
        "announced_date": "2022-05-05",
        "closed_date": "2022-07-08",
        "value": "2.1B",
        "reason": "Improve order fulfillment and logistics for merchants"
    },
    {
        "acquirer": "Tesla", "acq_ticker": "TSLA",
        "target": "Maxwell Technologies", "target_ticker": "MXWL",
        "announced_date": "2019-02-04",
        "closed_date": "2019-05-16",
        "value": "218M",
        "reason": "Acquire ultracapacitor tech to boost battery innovations"
    },
    {
        "acquirer": "Apple", "acq_ticker": "AAPL",
        "target": "Beats Electronics", "target_ticker": None,
        "announced_date": "2014-05-28",
        "closed_date": "2014-08-01",
        "value": "3B",
        "reason": "Enhance Apple Music and hardware portfolio"
    },
    {
        "acquirer": "Meta (Facebook)", "acq_ticker": "META",
        "target": "CTRL-labs", "target_ticker": None,
        "announced_date": "2019-09-23",
        "closed_date": "2020-03-10",
        "value": "1B",
        "reason": "Acquire brain-computer interface technology for future AR/VR products"
    },
    {
        "acquirer": "ServiceNow", "acq_ticker": "NOW",
        "target": "Era Software", "target_ticker": None,
        "announced_date": "2022-10-03",
        "closed_date": "2022-11-22",
        "value": "Undisclosed",
        "reason": "Expand observability and log management for enterprise IT operations"
    },
    {
        "acquirer": "Qualtrics", "acq_ticker": "XM",
        "target": "Clarabridge", "target_ticker": None,
        "announced_date": "2021-07-29",
        "closed_date": "2021-10-01",
        "value": "1.125B",
        "reason": "Enhance AI-powered customer experience and sentiment analysis"
    },
    {
        "acquirer": "Square (Block Inc.)", "acq_ticker": "SQ",
        "target": "Afterpay", "target_ticker": "APT.AX",
        "announced_date": "2021-08-01",
        "closed_date": "2022-01-31",
        "value": "29B",
        "reason": "Expand BNPL (Buy Now, Pay Later) offerings globally"
    },
    {
        "acquirer": "DoorDash", "acq_ticker": "DASH",
        "target": "Wolt", "target_ticker": None,
        "announced_date": "2021-11-09",
        "closed_date": "2022-05-31",
        "value": "8.1B",
        "reason": "Expand food delivery operations across Europe and Asia"
    },
    {
        "acquirer": "Oracle", "acq_ticker": "ORCL",
        "target": "Cerner", "target_ticker": "CERN",
        "announced_date": "2021-12-20",
        "closed_date": "2022-06-08",
        "value": "28.3B",
        "reason": "Strengthen healthcare data and analytics footprint"
    },
    {
        "acquirer": "Google (Alphabet)", "acq_ticker": "GOOGL",
        "target": "Looker", "target_ticker": None,
        "announced_date": "2019-06-06",
        "closed_date": "2020-02-13",
        "value": "2.6B",
        "reason": "Bolster Google Cloud's analytics and business intelligence offerings"
    },
    {
        "acquirer": "Twilio", "acq_ticker": "TWLO",
        "target": "Segment", "target_ticker": None,
        "announced_date": "2020-10-12",
        "closed_date": "2020-11-02",
        "value": "3.2B",
        "reason": "Integrate customer data platform for personalized communications"
    },
    {
        "acquirer": "Uber Technologies", "acq_ticker": "UBER",
        "target": "Postmates", "target_ticker": None,
        "announced_date": "2020-07-06",
        "closed_date": "2020-12-01",
        "value": "2.65B",
        "reason": "Consolidate U.S. food delivery market to compete with DoorDash"
    },
    {
        "acquirer": "Thoma Bravo", "acq_ticker": None,
        "target": "Anaplan", "target_ticker": "PLAN",
        "announced_date": "2022-03-20",
        "closed_date": "2022-06-22",
        "value": "10.7B",
        "reason": "Privatize cloud-based planning software; deal restructured after pricing dispute"
    },
    {
        "acquirer": "Facebook (Meta)", "acq_ticker": "META",
        "target": "Onavo", "target_ticker": None,
        "announced_date": "2013-10-17",
        "closed_date": "2013-11-18",
        "value": "100M",
        "reason": "Acquire mobile analytics startup to improve ad targeting"
    },
    {
        "acquirer": "Amazon", "acq_ticker": "AMZN",
        "target": "Zappos", "target_ticker": None,
        "announced_date": "2009-07-22",
        "closed_date": "2009-11-12",
        "value": "1.2B",
        "reason": "Enter the online apparel and footwear market"
    },
    {
        "acquirer": "Adobe", "acq_ticker": "ADBE",
        "target": "Behance", "target_ticker": None,
        "announced_date": "2012-12-19",
        "closed_date": "2012-12-19",
        "value": "150M",
        "reason": "Integrate creative portfolio platform into Creative Cloud"
    },
    {
        "acquirer": "Intel", "acq_ticker": "INTC",
        "target": "Mobileye", "target_ticker": "MBLY",
        "announced_date": "2017-03-13",
        "closed_date": "2017-08-08",
        "value": "15.3B",
        "reason": "Lead in autonomous vehicle vision technology"
    },
    {
        "acquirer": "Salesforce", "acq_ticker": "CRM",
        "target": "Vlocity", "target_ticker": None,
        "announced_date": "2020-02-25",
        "closed_date": "2020-02-25",
        "value": "1.33B",
        "reason": "Enhance industry-specific cloud software on Salesforce platform"
    },
    {
        "acquirer": "S&P Global", "acq_ticker": "SPGI",
        "target": "IHS Markit", "target_ticker": None,
        "announced_date": "2020-11-30",
        "closed_date": "2022-02-28",
        "value": "44B",
        "reason": "Create a global information powerhouse in finance and energy"
    },
    {
        "acquirer": "Morgan Stanley", "acq_ticker": "MS",
        "target": "E*TRADE", "target_ticker": None,
        "announced_date": "2020-02-20",
        "closed_date": "2020-10-02",
        "value": "13B",
        "reason": "Expand wealth management capabilities and client base"
    },
    {
        "acquirer": "ZoomInfo Technologies", "acq_ticker": "ZI",
        "target": "Chorus.ai", "target_ticker": None,
        "announced_date": "2021-02-18",
        "closed_date": "2021-02-18",
        "value": "575M",
        "reason": "Enhance conversational intelligence in sales workflows"
    },
    {
        "acquirer": "Visa Inc.", "acq_ticker": "V",
        "target": "Earthport", "target_ticker": None,
        "announced_date": "2019-10-25",
        "closed_date": "2020-03-20",
        "value": "320M",
        "reason": "Extend cross-border payments capabilities"
    },
    {
        "acquirer": "Amazon", "acq_ticker": "AMZN",
        "target": "Ring", "target_ticker": None,
        "announced_date": "2018-02-27",
        "closed_date": "2018-10-04",
        "value": "1.2B",
        "reason": "Extend smart home security and amplify Echo and Alexa ecosystem"
    },
    {
        "acquirer": "Uber Technologies", "acq_ticker": "UBER",
        "target": "Careem", "target_ticker": None,
        "announced_date": "2019-03-26",
        "closed_date": "2020-01-18",
        "value": "3.1B",
        "reason": "Expand into Middle East and North Africa rideshare and delivery markets"
    },
    {
        "acquirer": "Alphabet (Google)", "acq_ticker": "GOOGL",
        "target": "DeepMind", "target_ticker": None,
        "announced_date": "2014-01-26",
        "closed_date": "2014-09-26",
        "value": "500M",
        "reason": "Boost AI research and leadership in machine learning"
    },
    {
        "acquirer": "Adobe Inc.", "acq_ticker": "ADBE",
        "target": "Magento", "target_ticker": None,
        "announced_date": "2018-05-21",
        "closed_date": "2018-06-19",
        "value": "1.68B",
        "reason": "Expand e-commerce offerings within Adobe Experience Cloud"
    },
    {
        "acquirer": "Facebook (Meta)", "acq_ticker": "META",
        "target": "Instagram", "target_ticker": None,
        "announced_date": "2012-04-09",
        "closed_date": "2012-09-06",
        "value": "1B",
        "reason": "Secure leading visual social platform to drive mobile growth"
    },
    {
        "acquirer": "Microsoft", "acq_ticker": "MSFT",
        "target": "Nokia's Devices & Services Division", "target_ticker": None,
        "announced_date": "2013-09-03",
        "closed_date": "2014-04-25",
        "value": "7.2B",
        "reason": "Strengthen hardware presence and Windows Phone ecosystem"
    },
    {
        "acquirer": "Intel Corporation", "acq_ticker": "INTC",
        "target": "McAfee", "target_ticker": None,
        "announced_date": "2009-08-18",
        "closed_date": "2010-02-12",
        "value": "7.68B",
        "reason": "Add endpoint security to core CPU business"
    },
    {
        "acquirer": "Google", "acq_ticker": "GOOGL",
        "target": "YouTube", "target_ticker": None,
        "announced_date": "2006-10-09",
        "closed_date": "2006-11-13",
        "value": "1.65B",
        "reason": "Add leading online video platform to accelerate ad revenue"
    },
    {
        "acquirer": "Oracle Corporation", "acq_ticker": "ORCL",
        "target": "Taleo", "target_ticker": None,
        "announced_date": "2012-02-06",
        "closed_date": "2012-06-26",
        "value": "1.9B",
        "reason": "Enter the talent management and recruiting software space"
    },
    {
        "acquirer": "IBM", "acq_ticker": "IBM",
        "target": "The Weather Company", "target_ticker": None,
        "announced_date": "2015-10-28",
        "closed_date": "2016-01-29",
        "value": "2B",
        "reason": "Integrate weather data, analytics into Watson and IoT offerings"
    },
    {
        "acquirer": "Microsoft", "acq_ticker": "MSFT",
        "target": "LinkedIn", "target_ticker": "LNKD",
        "announced_date": "2016-06-13",
        "closed_date": "2016-12-08",
        "value": "26.2B",
        "reason": "Add professional networking to Microsoft's productivity and cloud platforms"
    },
    {
        "acquirer": "Apple", "acq_ticker": "AAPL",
        "target": "Shazam", "target_ticker": None,
        "announced_date": "2017-12-11",
        "closed_date": "2018-09-24",
        "value": "400M",
        "reason": "Integrate music recognition capabilities into Apple Music and iOS ecosystem"
    },
    {
        "acquirer": "Oracle Corporation", "acq_ticker": "ORCL",
        "target": "Micros Systems", "target_ticker": None,
        "announced_date": "2014-05-23",
        "closed_date": "2014-10-03",
        "value": "5.3B",
        "reason": "Enhance Oracle's cloud and on‑premises industry‑specific software solutions"
    },
    {
        "acquirer": "Amazon", "acq_ticker": "AMZN",
        "target": "Whole Foods Market", "target_ticker": "WFM",
        "announced_date": "2017-06-16",
        "closed_date": "2017-08-28",
        "value": "13.7B",
        "reason": "Expand Amazon's brick‑and‑mortar grocery footprint and Prime synergy"
    },
    {
        "acquirer": "Salesforce", "acq_ticker": "CRM",
        "target": "MuleSoft", "target_ticker": "MULE",
        "announced_date": "2018-03-20",
        "closed_date": "2018-05-02",
        "value": "6.5B",
        "reason": "Add API integration capabilities to Salesforce platform"
    },
    {
        "acquirer": "Salesforce", "acq_ticker": "CRM",
        "target": "Tableau Software", "target_ticker": "DATA",
        "announced_date": "2019-06-10",
        "closed_date": "2019-08-01",
        "value": "15.7B",
        "reason": "Boost analytics and BI offerings within Salesforce ecosystem"
    },
    {
        "acquirer": "Adobe", "acq_ticker": "ADBE",
        "target": "Figma", "target_ticker": None,
        "announced_date": "2022-09-15",
        "closed_date": "2023-07-15",
        "value": "20B",
        "reason": "Enhance collaborative design capabilities and grow creative cloud suite"
    },
    {
        "acquirer": "Microsoft", "acq_ticker": "MSFT",
        "target": "Activision Blizzard", "target_ticker": "ATVI",
        "announced_date": "2022-01-18",
        "closed_date": "2023-10-13",
        "value": "68.7B",
        "reason": "Expand gaming and metaverse capabilities through major publisher assets"
    },
    {
        "acquirer": "Oracle Corporation", "acq_ticker": "ORCL",
        "target": "Cerner Corporation", "target_ticker": "CERN",
        "announced_date": "2021-12-20",
        "closed_date": "2022-06-08",
        "value": "28.3B",
        "reason": "Strengthen healthcare IT and EHR offerings; Oracle's largest acquisition"
    },
    {
        "acquirer": "Oracle Corporation", "acq_ticker": "ORCL",
        "target": "NetSuite", "target_ticker": "N",
        "announced_date": "2016-07-28",
        "closed_date": "2016-11-07",
        "value": "9.3B",
        "reason": "Expand cloud ERP and financials offerings; bolster Oracle Cloud footprint"
    },
    {
        "acquirer": "Broadcom Inc.", "acq_ticker": "AVGO",
        "target": "Symantec Enterprise Security", "target_ticker": None,
        "announced_date": "2019-08-09",
        "closed_date": "2019-11-05",
        "value": "10.7B",
        "reason": "Strengthen cybersecurity software portfolio"
    },
    {
        "acquirer": "Adobe Inc.", "acq_ticker": "ADBE",
        "target": "Marketo", "target_ticker": None,
        "announced_date": "2018-09-20",
        "closed_date": "2018-11-19",
        "value": "4.75B",
        "reason": "Add B2B marketing automation to Adobe Experience Cloud"
    },
    {
        "acquirer": "Cisco Systems", "acq_ticker": "CSCO",
        "target": "Meraki", "target_ticker": None,
        "announced_date": "2012-11-18",
        "closed_date": "2013-02-06",
        "value": "1.2B",
        "reason": "Enter cloud-managed networking space"
    },
    {
        "acquirer": "Facebook (Meta)", "acq_ticker": "META",
        "target": "Giphy", "target_ticker": None,
        "announced_date": "2020-05-15",
        "closed_date": "2020-05-15",
        "value": "400M",
        "reason": "Integrate GIF search into Instagram and messaging services"
    },
    {
        "acquirer": "Thermo Fisher Scientific", "acq_ticker": "TMO",
        "target": "PPD", "target_ticker": None,
        "announced_date": "2021-11-16",
        "closed_date": "2022-05-11",
        "value": "17.4B",
        "reason": "Expand clinical research services via contract research organization"
    },
    {
        "acquirer": "Disney", "acq_ticker": "DIS",
        "target": "21st Century Fox", "target_ticker": None,
        "announced_date": "2017-12-14",
        "closed_date": "2019-03-20",
        "value": "71.3B",
        "reason": "Acquire film, TV, and international assets to enhance scale, stream content"
    },
    {
        "acquirer": "Blackstone Group", "acq_ticker": "BX",
        "target": "Ancestry.com", "target_ticker": None,
        "announced_date": "2020-08-05",
        "closed_date": "2020-12-04",
        "value": "4.7B",
        "reason": "Take private leading consumer genomics and family history platform"
    },
    {
        "acquirer": "Dell Technologies", "acq_ticker": "DELL",
        "target": "EMC Corporation", "target_ticker": None,
        "announced_date": "2015-10-12",
        "closed_date": "2016-09-07",
        "value": "67B",
        "reason": "Privatize EMC to pivot Dell toward enterprise IT and virtualization"
    },
    {
        "acquirer": "Uber Technologies", "acq_ticker": "UBER",
        "target": "Otto", "target_ticker": None,
        "announced_date": "2016-08-18",
        "closed_date": "2016-09-30",
        "value": "680M",
        "reason": "Acquire self-driving truck startup to accelerate AV R&D"
    },
    {
        "acquirer": "Cisco Systems", "acq_ticker": "CSCO",
        "target": "Acacia Communications", "target_ticker": "ACIA",
        "announced_date": "2019-07-22",
        "closed_date": "2021-03-26",
        "value": "4.5B",
        "reason": "Network optics leader; deal renegotiated after China approval delay"
    },
    {
        "acquirer": "IBM", "acq_ticker": "IBM",
        "target": "Red Hat", "target_ticker": "RHT",
        "announced_date": "2018-10-28",
        "closed_date": "2019-07-09",
        "value": "34B",
        "reason": "Boost hybrid-cloud strategy; largest software acquisition ever"
    },
    {
        "acquirer": "Clearwater Analytics", "acq_ticker": "CWAN",
        "target": "Enfusion", "target_ticker": "ENFN",
        "announced_date": "2025-01-13",
        "closed_date": "2025-04-21",
        "value": "1.5B",
        "reason": "Create unified front-to-back SaaS investment platform"
    },
    {
        "acquirer": "Shift4 Payments", "acq_ticker": "FOUR",
        "target": "Global Blue", "target_ticker": "GB",
        "announced_date": "2025-02-18",
        "closed_date": "2025-07-02",
        "value": "1.5B equity ($2.5B EV)",
        "reason": "Expand payments tech in luxury retail & tax-free shopping"
    },
    {
        "acquirer": "Honeywell", "acq_ticker": "HON",
        "target": "Carrier Global – Global Access Solutions", "target_ticker": "CARR",
        "announced_date": "2023-12-08",
        "closed_date": "2024-06-03",
        "value": "4.95B",
        "reason": "Expand building automation and security portfolio"
    },
    {
        "acquirer": "Roark Capital", "acq_ticker": None,
        "target": "Subway", "target_ticker": None,
        "announced_date": "2023-08-24",
        "closed_date": "2024-04-30",
        "value": "9.6B",
        "reason": "Private‑equity take‑private; growth and franchise optimization"
    },
    {
        "acquirer": "Diamondback Energy", "acq_ticker": "FANG",
        "target": "Endeavor Energy Resources", "target_ticker": None,
        "announced_date": "2024-02-12",
        "closed_date": "2024-09-11",
        "value": "26B",
        "reason": "Create Permian Basin powerhouse; accelerate consolidation"
    },
    {
        "acquirer": "CACI International", "acq_ticker": "CACI",
        "target": "Azure Summit Technology", "target_ticker": None,
        "announced_date": "2024-09-16",
        "closed_date": "2024-10-30",
        "value": "1.275B",
        "reason": "Enhance RF/electronics offerings for defense/intel markets"
    },
    {
        "acquirer": "Boeing", "acq_ticker": "BA",
        "target": "Spirit AeroSystems", "target_ticker": "SPR",
        "announced_date": "2024-07-01",
        "closed_date": "2025-07-01",
        "value": "4.7B equity (8.3B enterprise)",
        "reason": "Reintegrate key aerostructures supplier; improve supply chain control"
    },
    {
        "acquirer": "Honeywell", "acq_ticker": "HON",
        "target": "CAES Systems Holdings", "target_ticker": None,
        "announced_date": "2024-06-20",
        "closed_date": "2024-09-04",
        "value": "1.9B",
        "reason": "Boost defense technology portfolio with RF systems"
    },
    {
        "acquirer": "ONEOK", "acq_ticker": "OKE",
        "target": "EnLink Midstream", "target_ticker": None,
        "announced_date": "2024-10-15",
        "closed_date": "2025-01-31",
        "value": "4.3B",
        "reason": "Fully integrate midstream infrastructure; simplify structure"
    },
    {
        "acquirer": "Chevron", "acq_ticker": "CVX",
        "target": "Hess Corporation", "target_ticker": "HES",
        "announced_date": "2023-10-23",
        "closed_date": "2025-07-18",
        "value": "53B",
        "reason": "Gain control of key Guyana offshore assets; strategic energy expansion"
    },
    {
        "acquirer": "Synopsys", "acq_ticker": "SNPS",
        "target": "Ansys", "target_ticker": "ANSS",
        "announced_date": "2024-01-16",
        "closed_date": "2025-07-17",
        "value": "35B",
        "reason": "Expand EDA software synergy"
    },
    {
        "acquirer": "HPE", "acq_ticker": "HPE",
        "target": "Juniper Networks", "target_ticker": "JNPR",
        "announced_date": "2024-01-09",
        "closed_date": "2025-07-02",
        "value": "14B",
        "reason": "Boost networking portfolio; SD-WAN, AI-ready infrastructure"
    },
    {
        "acquirer": "Flywire", "acq_ticker": "FLYW",
        "target": "Sertifi", "target_ticker": None,
        "announced_date": "2024-02-22",
        "closed_date": "2024-04-05",
        "value": "145M",
        "reason": "Enhance corporate payments platform"
    },
    {
        "acquirer": "Sycamore Partners", "acq_ticker": None,
        "target": "Walgreens Boots Alliance", "target_ticker": "WBA",
        "announced_date": "2023-08-15",
        "closed_date": "2025-02-07",
        "value": "9.0B",
        "reason": "Take-private drugstore chain for restructuring"
    }
]

def main():
    """Main function to analyze all deals and create Excel file"""
    print("Starting CAPM analysis for successful acquisitions...")
    
    # Define windows (in trading days)
    windows = [1, 3, 7, 21, 63, 126]  # 1D, 3D, 1W, 1M, 3M, 6M
    
    # Initialize results list
    all_results = []
    
    # Analyze each deal
    for i, deal in enumerate(deals):
        print(f"Processing deal {i+1}/{len(deals)}: {deal['acquirer']} -> {deal['target']}")
        
        # Analyze acquirer
        if deal['acq_ticker']:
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
            announce_results = analyze_deal_capm(deal, 'announce', windows)
            acquirer_row.update(announce_results)
            
            # Analyze close event for acquirer
            close_results = analyze_deal_capm(deal, 'close', windows)
            acquirer_row.update(close_results)
            
            all_results.append(acquirer_row)
        
        # Analyze target if it has a ticker
        if deal['target_ticker']:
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
            
            # Create a target deal object for analysis
            target_deal = {
                'acq_ticker': deal['target_ticker'],  # Use target ticker as the stock to analyze
                'announced_date': deal['announced_date'],
                'closed_date': deal['closed_date']
            }
            
            # Analyze announcement event for target
            announce_results = analyze_deal_capm(target_deal, 'announce', windows)
            target_row.update(announce_results)
            
            # Analyze close event for target
            close_results = analyze_deal_capm(target_deal, 'close', windows)
            target_row.update(close_results)
            
            all_results.append(target_row)
    
    # Create DataFrame
    df = pd.DataFrame(all_results)
    
    # Reorder columns to match your desired format
    column_order = [
        'Stock Ticker', 'Company', 'Role', 'Deal', 'Announced Date', 'Closed Date', 
        'Deal Value', 'Reason', 'beta', 'expected_return'
    ]
    
    # Add abnormal return columns
    for event in ['announce', 'close']:
        for window in windows:
            if window == 1:
                window_name = "1D"
            elif window == 3:
                window_name = "3D"
            elif window == 7:
                window_name = "1W"
            elif window == 21:
                window_name = "1M"
            elif window == 63:
                window_name = "3M"
            elif window == 126:
                window_name = "6M"
            column_order.append(f"{event}_{window_name}_AR")
    
    # Reorder columns
    df = df[column_order]
    
    # Save to Excel
    filename = "Successful_MA_Abnormal_Returns_Final.xlsx"
    df.to_excel(filename, index=False, sheet_name='CAPM Analysis')
    
    print(f"\nAnalysis complete! Results saved to {filename}")
    print(f"Total deals analyzed: {len(df)}")
    
    # Print summary statistics
    print("\nSummary Statistics:")
    print("=" * 50)
    
    for event in ['announce', 'close']:
        print(f"\n{event.upper()} Event Abnormal Returns:")
        for window in windows:
            if window == 1:
                window_name = "1D"
            elif window == 3:
                window_name = "3D"
            elif window == 7:
                window_name = "1W"
            elif window == 21:
                window_name = "1M"
            elif window == 63:
                window_name = "3M"
            elif window == 126:
                window_name = "6M"
            col = f"{event}_{window_name}_AR"
            if col in df.columns:
                mean_ar = df[col].mean()
                std_ar = df[col].std()
                print(f"  {window_name}: Mean = {mean_ar:.2f}%, Std = {std_ar:.2f}%")
    
    return df

if __name__ == "__main__":
    results_df = main() 