# Import the deals from the main analysis file
exec(open('capm_analysis_simple.py').read())

print(f'Total deals: {len(deals)}')
acquirers_with_tickers = sum(1 for deal in deals if deal['acq_ticker'])
targets_with_tickers = sum(1 for deal in deals if deal['target_ticker'])
print(f'Deals with acquirer tickers: {acquirers_with_tickers}')
print(f'Deals with target tickers: {targets_with_tickers}')
print(f'Expected total observations: {acquirers_with_tickers + targets_with_tickers}')

# Count deals with both tickers
both_tickers = sum(1 for deal in deals if deal['acq_ticker'] and deal['target_ticker'])
print(f'Deals with both acquirer and target tickers: {both_tickers}')

# Count deals with only acquirer ticker
only_acquirer = sum(1 for deal in deals if deal['acq_ticker'] and not deal['target_ticker'])
print(f'Deals with only acquirer ticker: {only_acquirer}')

# Count deals with only target ticker
only_target = sum(1 for deal in deals if not deal['acq_ticker'] and deal['target_ticker'])
print(f'Deals with only target ticker: {only_target}')

# Count deals with no tickers
no_tickers = sum(1 for deal in deals if not deal['acq_ticker'] and not deal['target_ticker'])
print(f'Deals with no tickers: {no_tickers}')

print(f'\nVerification: {both_tickers + only_acquirer + only_target + no_tickers} = {len(deals)}') 