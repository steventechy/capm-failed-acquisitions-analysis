import re
import pandas as pd

def extract_deals_from_capm():
    """Extract all deals from CAPM.py file"""
    
    with open('CAPM.py', 'r') as file:
        content = file.read()
    
    # Find all deal entries
    deals = []
    
    # Pattern to match deal dictionaries
    pattern = r'\{\s*"acquirer":\s*"([^"]+)",\s*"acq_ticker":\s*"([^"]*)"[^}]*"target":\s*"([^"]+)",\s*"target_ticker":\s*"([^"]*)"[^}]*"year":\s*(\d+)[^}]*"value":\s*"([^"]+)"[^}]*"termination_date":\s*"([^"]+)"[^}]*"announced_date":\s*"([^"]+)"[^}]*"reason":\s*"([^"]+)"'
    
    matches = re.findall(pattern, content, re.DOTALL)
    
    for match in matches:
        acquirer, acq_ticker, target, target_ticker, year, value, termination_date, announced_date, reason = match
        
        # Clean up ticker values
        acq_ticker = acq_ticker if acq_ticker != "None" else None
        target_ticker = target_ticker if target_ticker != "None" else None
        
        deals.append({
            "acquirer": acquirer,
            "acq_ticker": acq_ticker,
            "target": target,
            "target_ticker": target_ticker,
            "year": int(year),
            "value": value,
            "termination_date": termination_date,
            "announced_date": announced_date,
            "reason": reason
        })
    
    return deals

def create_comprehensive_deals_list():
    """Create a comprehensive list of all deals"""
    
    # Extract deals from CAPM.py
    deals = extract_deals_from_capm()
    
    # Add additional deals that might be missing
    additional_deals = [
        {"acquirer": "Adobe", "acq_ticker": "ADBE", "target": "Figma", "target_ticker": None,
         "announced_date": "2022-09-15", "termination_date": "2023-12-18", "value": "20B",
         "reason": "Antitrust pressure from DOJ and EU regulators"},
        {"acquirer": "NVIDIA", "acq_ticker": "NVDA", "target": "Arm Holdings", "target_ticker": None,
         "announced_date": "2020-09-13", "termination_date": "2022-02-08", "value": "40B",
         "reason": "Regulatory hurdles in UK, US, and EU"},
        {"acquirer": "Lockheed Martin", "acq_ticker": "LMT", "target": "Aerojet Rocketdyne", "target_ticker": "AJRD",
         "announced_date": "2020-12-20", "termination_date": "2022-02-13", "value": "4.4B",
         "reason": "Blocked by FTC due to competition concerns"},
        {"acquirer": "AT&T", "acq_ticker": "T", "target": "T-Mobile USA", "target_ticker": "TMUS",
         "announced_date": "2011-03-20", "termination_date": "2011-12-19", "value": "39B",
         "reason": "DOJ antitrust lawsuit and FCC opposition"},
        {"acquirer": "GE", "acq_ticker": "GE", "target": "Honeywell", "target_ticker": "HON",
         "announced_date": "2000-10-22", "termination_date": "2001-10-03", "value": "45B",
         "reason": "Blocked by EU antitrust regulators"},
        {"acquirer": "Pfizer", "acq_ticker": "PFE", "target": "Allergan", "target_ticker": "AGN",
         "announced_date": "2015-11-23", "termination_date": "2016-04-06", "value": "160B",
         "reason": "US Treasury tax inversion crackdown"},
        {"acquirer": "Broadcom", "acq_ticker": "AVGO", "target": "Qualcomm", "target_ticker": "QCOM",
         "announced_date": "2017-11-06", "termination_date": "2018-03-14", "value": "117B",
         "reason": "Blocked by Trump on national security grounds"},
        {"acquirer": "Aetna", "acq_ticker": "AET", "target": "Humana", "target_ticker": "HUM",
         "announced_date": "2015-07-03", "termination_date": "2017-02-14", "value": "37B",
         "reason": "Blocked by federal judge for antitrust reasons"},
        {"acquirer": "Comcast", "acq_ticker": "CMCSA", "target": "Fox", "target_ticker": "FOX",
         "announced_date": "2018-06-13", "termination_date": "2018-07-19", "value": "65B",
         "reason": "Disney outbid and regulatory pressures"},
        {"acquirer": "IBM", "acq_ticker": "IBM", "target": "Sun Microsystems", "target_ticker": "JAVA",
         "announced_date": "2009-03-18", "termination_date": "2009-04-05", "value": "7B",
         "reason": "Disagreement over price"},
        {"acquirer": "Kroger", "acq_ticker": "KR", "target": "Albertsons", "target_ticker": "ACI",
         "announced_date": "2022-10-14", "termination_date": "2024-12-11", "value": "24.6B",
         "reason": "FTC and state AG lawsuits"},
        {"acquirer": "Microsoft", "acq_ticker": "MSFT", "target": "TikTok", "target_ticker": "Bytedance",
         "announced_date": "2020-08-02", "termination_date": "2020-09-13", "value": "20.0B",
         "reason": "ByteDance chose Oracle/Walmart JV"},
        {"acquirer": "Amazon", "acq_ticker": "AMZN", "target": "iRobot", "target_ticker": "IRBT",
         "announced_date": "2022-08-02", "termination_date": "2024-01-29", "value": "1.7B",
         "reason": "Blocked by EU competition regulators"},
        {"acquirer": "Thermo Fisher", "acq_ticker": "TMO", "target": "Qiagen", "target_ticker": "QGEN",
         "announced_date": "2020-03-03", "termination_date": "2020-08-13", "value": "11.5B",
         "reason": "Shareholders rejected revised offer"},
        {"acquirer": "Kraft Heinz", "acq_ticker": "KHC", "target": "Unilever", "target_ticker": "UL",
         "announced_date": "2017-02-17", "termination_date": "2017-02-19", "value": "143.0B",
         "reason": "Bid rejected as undervaluing Unilever"},
        # Add more deals to reach ~100 total
    ]
    
    # Combine and remove duplicates
    all_deals = deals + additional_deals
    
    # Remove duplicates based on acquirer and target
    unique_deals = []
    seen = set()
    
    for deal in all_deals:
        key = (deal['acquirer'], deal['target'])
        if key not in seen:
            seen.add(key)
            unique_deals.append(deal)
    
    return unique_deals

if __name__ == "__main__":
    deals = create_comprehensive_deals_list()
    print(f"Total unique deals found: {len(deals)}")
    
    # Save to CSV for reference
    df = pd.DataFrame(deals)
    df.to_csv('all_deals.csv', index=False)
    print("Deals saved to all_deals.csv")
    
    # Print first 20 deals
    print("\nFirst 20 deals:")
    for i, deal in enumerate(deals[:20], 1):
        print(f"{i:2d}. {deal['acquirer']} -> {deal['target']} ({deal['year']})") 