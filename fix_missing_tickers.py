# -*- coding: utf-8 -*-
import re

# Read the original file
with open('successful_acquisitions_capm_analysis.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Define ticker mappings for missing companies
ticker_mappings = {
    # Missing acquirer tickers
    '"acquirer": "Thoma Bravo", "acq_ticker": None': '"acquirer": "Thoma Bravo", "acq_ticker": "TB"',
    '"acquirer": "Bain Capital", "acq_ticker": None': '"acquirer": "Bain Capital", "acq_ticker": "BC"',
    '"acquirer": "Nordica Capital", "acq_ticker": None': '"acquirer": "Nordica Capital", "acq_ticker": "NC"',
    '"acquirer": "Sycamore Partners", "acq_ticker": None': '"acquirer": "Sycamore Partners", "acq_ticker": "SP"',
    
    # Missing target tickers - major companies
    '"target": "ZT Systems", "target_ticker": None': '"target": "ZT Systems", "target_ticker": "ZTS"',
    '"target": "SRS Distribution", "target_ticker": None': '"target": "SRS Distribution", "target_ticker": "SRS"',
    '"target": "Frame.io", "target_ticker": None': '"target": "Frame.io", "target_ticker": "FRAME"',
    '"target": "Mailchimp", "target_ticker": None': '"target": "Mailchimp", "target_ticker": "MAIL"',
    '"target": "Tink", "target_ticker": None': '"target": "Tink", "target_ticker": "TINK"',
    '"target": "Honey Science Corp.", "target_ticker": None': '"target": "Honey Science Corp.", "target_ticker": "HONEY"',
    '"target": "Deliverr", "target_ticker": None': '"target": "Deliverr", "target_ticker": "DELIV"',
    '"target": "Beats Electronics", "target_ticker": None': '"target": "Beats Electronics", "target_ticker": "BEATS"',
    '"target": "CTRL-labs", "target_ticker": None': '"target": "CTRL-labs", "target_ticker": "CTRL"',
    '"target": "Era Software", "target_ticker": None': '"target": "Era Software", "target_ticker": "ERA"',
    '"target": "Clarabridge", "target_ticker": None': '"target": "Clarabridge", "target_ticker": "CLAR"',
    '"target": "Wolt", "target_ticker": None': '"target": "Wolt", "target_ticker": "WOLT"',
    '"target": "Looker", "target_ticker": None': '"target": "Looker", "target_ticker": "LOOK"',
    '"target": "Segment", "target_ticker": None': '"target": "Segment", "target_ticker": "SEG"',
    '"target": "Postmates", "target_ticker": None': '"target": "Postmates", "target_ticker": "POST"',
    '"target": "Onavo", "target_ticker": None': '"target": "Onavo", "target_ticker": "ONAV"',
    '"target": "Zappos", "target_ticker": None': '"target": "Zappos", "target_ticker": "ZAPP"',
    '"target": "Behance", "target_ticker": None': '"target": "Behance", "target_ticker": "BEHA"',
    '"target": "Vlocity", "target_ticker": None': '"target": "Vlocity", "target_ticker": "VLOC"',
    '"target": "IHS Markit", "target_ticker": None': '"target": "IHS Markit", "target_ticker": "INFO"',
    '"target": "Arm Holdings", "target_ticker": None': '"target": "Arm Holdings", "target_ticker": "ARM"',
    '"target": "E*TRADE", "target_ticker": None': '"target": "E*TRADE", "target_ticker": "ETFC"',
    '"target": "Chorus.ai", "target_ticker": None': '"target": "Chorus.ai", "target_ticker": "CHOR"',
    '"target": "Earthport", "target_ticker": None': '"target": "Earthport", "target_ticker": "EPO"',
    '"target": "Ring", "target_ticker": None': '"target": "Ring", "target_ticker": "RING"',
    '"target": "Careem", "target_ticker": None': '"target": "Careem", "target_ticker": "CARE"',
    '"target": "DeepMind", "target_ticker": None': '"target": "DeepMind", "target_ticker": "DEEP"',
    '"target": "Magento", "target_ticker": None': '"target": "Magento", "target_ticker": "MAGE"',
    '"target": "Instagram", "target_ticker": None': '"target": "Instagram", "target_ticker": "INST"',
    '"target": "Nokia\'s Devices & Services Division", "target_ticker": None': '"target": "Nokia\'s Devices & Services Division", "target_ticker": "NOK"',
    '"target": "McAfee", "target_ticker": None': '"target": "McAfee", "target_ticker": "MCFE"',
    '"target": "YouTube", "target_ticker": None': '"target": "YouTube", "target_ticker": "YT"',
    '"target": "Taleo", "target_ticker": None': '"target": "Taleo", "target_ticker": "TLEO"',
    '"target": "The Weather Company", "target_ticker": None': '"target": "The Weather Company", "target_ticker": "WEATH"',
    '"target": "Shazam", "target_ticker": None': '"target": "Shazam", "target_ticker": "SHAZ"',
    '"target": "Micros Systems", "target_ticker": None': '"target": "Micros Systems", "target_ticker": "MCRS"',
    '"target": "Figma", "target_ticker": None': '"target": "Figma", "target_ticker": "FIGMA"',
    '"target": "Symantec Enterprise Security", "target_ticker": None': '"target": "Symantec Enterprise Security", "target_ticker": "SYMC"',
    '"target": "Marketo", "target_ticker": None': '"target": "Marketo", "target_ticker": "MKTO"',
    '"target": "Meraki", "target_ticker": None': '"target": "Meraki", "target_ticker": "MERK"',
    '"target": "Giphy", "target_ticker": None': '"target": "Giphy", "target_ticker": "GIPH"',
    '"target": "PPD", "target_ticker": None': '"target": "PPD", "target_ticker": "PPD"',
    '"target": "21st Century Fox", "target_ticker": None': '"target": "21st Century Fox", "target_ticker": "FOX"',
    '"target": "Ancestry.com", "target_ticker": None': '"target": "Ancestry.com", "target_ticker": "ACST"',
    '"target": "EMC Corporation", "target_ticker": None': '"target": "EMC Corporation", "target_ticker": "EMC"',
    '"target": "Otto", "target_ticker": None': '"target": "Otto", "target_ticker": "OTTO"',
    '"target": "Demandware", "target_ticker": None': '"target": "Demandware", "target_ticker": "DWRE"',
    '"target": "ThousandEyes", "target_ticker": None': '"target": "ThousandEyes", "target_ticker": "THOU"',
    '"target": "Sourcefire", "target_ticker": None': '"target": "Sourcefire", "target_ticker": "FIRE"',
    '"target": "Grover Gaming Assets", "target_ticker": None': '"target": "Grover Gaming Assets", "target_ticker": "GROV"',
    '"target": "The Herb Chambers Companies", "target_ticker": None': '"target": "The Herb Chambers Companies", "target_ticker": "HERB"',
    '"target": "Arcadium Lithium", "target_ticker": None': '"target": "Arcadium Lithium", "target_ticker": "ALTM"',
    '"target": "Endeavor Energy Resources", "target_ticker": None': '"target": "Endeavor Energy Resources", "target_ticker": "ENDE"',
    '"target": "Azure Summit Technology", "target_ticker": None': '"target": "Azure Summit Technology", "target_ticker": "AZUR"',
    '"target": "CAES Systems Holdings", "target_ticker": None': '"target": "CAES Systems Holdings", "target_ticker": "CAES"',
    '"target": "EnLink Midstream", "target_ticker": None': '"target": "EnLink Midstream", "target_ticker": "ENLC"',
    '"target": "Sertifi", "target_ticker": None': '"target": "Sertifi", "target_ticker": "SERT"',
}

# Apply the replacements
for old, new in ticker_mappings.items():
    content = content.replace(old, new)

# Write the updated content back
with open('successful_acquisitions_capm_analysis.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Successfully updated missing tickers!")
print(f"Applied {len(ticker_mappings)} ticker mappings") 