# Count deals and expected observations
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
    }
]

print(f'Total deals: {len(deals)}')
acquirers_with_tickers = sum(1 for deal in deals if deal['acq_ticker'])
targets_with_tickers = sum(1 for deal in deals if deal['target_ticker'])
print(f'Deals with acquirer tickers: {acquirers_with_tickers}')
print(f'Deals with target tickers: {targets_with_tickers}')
print(f'Expected total observations: {acquirers_with_tickers + targets_with_tickers}')

# Show examples
print("\nExamples:")
for i, deal in enumerate(deals[:5]):
    print(f"Deal {i+1}: {deal['acquirer']} -> {deal['target']}")
    print(f"  Acquirer ticker: {deal['acq_ticker']}")
    print(f"  Target ticker: {deal['target_ticker']}")
    print() 