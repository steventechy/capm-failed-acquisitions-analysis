import numpy as np
import pandas as pd
from typing import Union, Optional, Tuple
import yfinance as yf
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta

class CAPM:
    """
    Capital Asset Pricing Model (CAPM) implementation
    
    This class provides functionality to calculate:
    - Beta coefficients for assets
    - Expected returns using CAPM
    - Risk premiums
    - Market risk analysis
    """
    
    def __init__(self, risk_free_rate: float = 0.02):
        """
        Initialize CAPM calculator
        
        Parameters:
        -----------
        risk_free_rate : float
            Annual risk-free rate (default: 0.02 or 2%)
        """
        self.risk_free_rate = risk_free_rate
        self.market_data = None
        self.asset_data = None
        self.beta = None
        self.alpha = None
        self.r_squared = None
        
    def fetch_data(self, asset_symbol: str, market_symbol: str = "^GSPC", 
                   start_date: str = "2020-01-01", end_date: str = None, 
                   interval: str = "1wk") -> None:
        """
        Fetch historical price data for asset and market
        
        Parameters:
        -----------
        asset_symbol : str
            Stock symbol for the asset (e.g., 'AAPL')
        market_symbol : str
            Market index symbol (default: '^GSPC' for S&P 500)
        start_date : str
            Start date for data (YYYY-MM-DD format)
        end_date : str
            End date for data (YYYY-MM-DD format), if None uses current date
        interval : str
            Data interval ('1d' for daily, '1wk' for weekly, '1mo' for monthly)
        """
        try:
            # Fetch asset data
            asset = yf.Ticker(asset_symbol)
            self.asset_data = asset.history(start=start_date, end=end_date, interval=interval)
            
            # Fetch market data
            market = yf.Ticker(market_symbol)
            self.market_data = market.history(start=start_date, end=end_date, interval=interval)
            
            print(f"Data fetched successfully for {asset_symbol} and {market_symbol} ({interval} intervals)")
            
        except Exception as e:
            print(f"Error fetching data: {e}")
            
    def calculate_returns(self, price_data: pd.DataFrame, method: str = 'log') -> pd.Series:
        """
        Calculate returns from price data
        
        Parameters:
        -----------
        price_data : pd.DataFrame
            DataFrame with 'Close' prices
        method : str
            Return calculation method ('log' or 'simple')
            
        Returns:
        --------
        pd.Series
            Series of returns
        """
        if method == 'log':
            returns = np.log(price_data['Close'] / price_data['Close'].shift(1))
        else:  # simple returns
            returns = (price_data['Close'] - price_data['Close'].shift(1)) / price_data['Close'].shift(1)
        
        return returns.dropna()
    
    def calculate_beta(self, asset_symbol: str = None, market_symbol: str = "^GSPC",
                      start_date: str = "2020-01-01", end_date: str = None,
                      interval: str = "1wk") -> float:
        """
        Calculate beta coefficient for an asset
        
        Parameters:
        -----------
        asset_symbol : str
            Stock symbol for the asset
        market_symbol : str
            Market index symbol
        start_date : str
            Start date for data
        end_date : str
            End date for data
        interval : str
            Data interval ('1d' for daily, '1wk' for weekly, '1mo' for monthly)
            
        Returns:
        --------
        float
            Beta coefficient
        """
        if asset_symbol:
            self.fetch_data(asset_symbol, market_symbol, start_date, end_date, interval)
        
        if self.asset_data is None or self.market_data is None:
            raise ValueError("No data available. Please fetch data first.")
        
        # Calculate returns
        asset_returns = self.calculate_returns(self.asset_data)
        market_returns = self.calculate_returns(self.market_data)
        
        # Align the data
        common_dates = asset_returns.index.intersection(market_returns.index)
        asset_returns = asset_returns[common_dates]
        market_returns = market_returns[common_dates]
        
        # Calculate beta using linear regression
        slope, intercept, r_value, p_value, std_err = stats.linregress(
            market_returns, asset_returns
        )
        
        self.beta = slope
        self.alpha = intercept
        self.r_squared = r_value ** 2
        
        return self.beta
    
    def calculate_multi_market_beta(self, asset_symbol: str, market_symbols: list = ["^GSPC", "VTI"],
                                   start_date: str = "2020-01-01", end_date: str = None,
                                   interval: str = "1wk") -> dict:
        """
        Calculate beta coefficients for an asset against multiple market indices
        
        Parameters:
        -----------
        asset_symbol : str
            Stock symbol for the asset
        market_symbols : list
            List of market index symbols
        start_date : str
            Start date for data
        end_date : str
            End date for data
        interval : str
            Data interval ('1d' for daily, '1wk' for weekly, '1mo' for monthly)
            
        Returns:
        --------
        dict
            Dictionary containing beta, alpha, and R-squared for each market
        """
        results = {}
        
        for market_symbol in market_symbols:
            try:
                # Fetch data for this market
                self.fetch_data(asset_symbol, market_symbol, start_date, end_date, interval)
                
                if self.asset_data is None or self.market_data is None:
                    results[market_symbol] = {"error": "No data available"}
                    continue
                
                # Calculate returns
                asset_returns = self.calculate_returns(self.asset_data)
                market_returns = self.calculate_returns(self.market_data)
                
                # Align the data
                common_dates = asset_returns.index.intersection(market_returns.index)
                asset_returns = asset_returns[common_dates]
                market_returns = market_returns[common_dates]
                
                # Calculate beta using linear regression
                slope, intercept, r_value, p_value, std_err = stats.linregress(
                    market_returns, asset_returns
                )
                
                results[market_symbol] = {
                    "beta": slope,
                    "alpha": intercept,
                    "r_squared": r_value ** 2,
                    "p_value": p_value,
                    "std_err": std_err,
                    "data_points": len(asset_returns)
                }
                
            except Exception as e:
                results[market_symbol] = {"error": str(e)}
        
        return results
    
    def calculate_expected_return(self, market_return: float) -> float:
        """
        Calculate expected return using CAPM formula
        
        Parameters:
        -----------
        market_return : float
            Expected market return
            
        Returns:
        --------
        float
            Expected return for the asset
        """
        if self.beta is None:
            raise ValueError("Beta not calculated. Please calculate beta first.")
        
        expected_return = self.risk_free_rate + self.beta * (market_return - self.risk_free_rate)
        return expected_return
    
    def calculate_risk_premium(self, market_return: float) -> float:
        """
        Calculate risk premium for the asset
        
        Parameters:
        -----------
        market_return : float
            Expected market return
            
        Returns:
        --------
        float
            Risk premium
        """
        expected_return = self.calculate_expected_return(market_return)
        return expected_return - self.risk_free_rate
    
    def get_capm_summary(self, market_return: float = 0.10) -> dict:
        """
        Get comprehensive CAPM analysis summary
        
        Parameters:
        -----------
        market_return : float
            Expected market return (default: 10%)
            
        Returns:
        --------
        dict
            Dictionary containing CAPM analysis results
        """
        if self.beta is None:
            raise ValueError("Beta not calculated. Please calculate beta first.")
        
        expected_return = self.calculate_expected_return(market_return)
        risk_premium = self.calculate_risk_premium(market_return)
        
        summary = {
            'beta': self.beta,
            'alpha': self.alpha,
            'r_squared': self.r_squared,
            'risk_free_rate': self.risk_free_rate,
            'market_return': market_return,
            'expected_return': expected_return,
            'risk_premium': risk_premium,
            'market_risk_premium': market_return - self.risk_free_rate
        }
        
        return summary
    
    def plot_regression(self, save_path: str = None) -> None:
        """
        Plot the regression line for beta calculation
        
        Parameters:
        -----------
        save_path : str
            Path to save the plot (optional)
        """
        if self.asset_data is None or self.market_data is None:
            raise ValueError("No data available. Please fetch data first.")
        
        # Calculate returns
        asset_returns = self.calculate_returns(self.asset_data)
        market_returns = self.calculate_returns(self.market_data)
        
        # Align the data
        common_dates = asset_returns.index.intersection(market_returns.index)
        asset_returns = asset_returns[common_dates]
        market_returns = market_returns[common_dates]
        
        # Create the plot
        plt.figure(figsize=(10, 6))
        plt.scatter(market_returns, asset_returns, alpha=0.6, s=20)
        
        # Add regression line
        x_range = np.linspace(market_returns.min(), market_returns.max(), 100)
        y_range = self.alpha + self.beta * x_range
        plt.plot(x_range, y_range, 'r-', linewidth=2, label=f'Beta = {self.beta:.3f}')
        
        plt.xlabel('Market Returns')
        plt.ylabel('Asset Returns')
        plt.title('CAPM Regression Analysis')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.show()
    
    def plot_multi_market_regression(self, asset_symbol: str, market_symbols: list = ["^GSPC", "VTI"],
                                   start_date: str = "2020-01-01", end_date: str = None,
                                   interval: str = "1wk", save_path: str = None) -> None:
        """
        Plot regression lines for multiple market indices
        
        Parameters:
        -----------
        asset_symbol : str
            Stock symbol for the asset
        market_symbols : list
            List of market index symbols
        start_date : str
            Start date for data
        end_date : str
            End date for data
        interval : str
            Data interval ('1d' for daily, '1wk' for weekly, '1mo' for monthly)
        save_path : str
            Path to save the plot (optional)
        """
        # Calculate betas for all markets
        results = self.calculate_multi_market_beta(asset_symbol, market_symbols, start_date, end_date, interval)
        
        # Create subplots
        fig, axes = plt.subplots(1, len(market_symbols), figsize=(6*len(market_symbols), 6))
        if len(market_symbols) == 1:
            axes = [axes]
        
        colors = ['red', 'blue', 'green', 'orange', 'purple']
        
        for i, market_symbol in enumerate(market_symbols):
            ax = axes[i]
            
            if "error" in results[market_symbol]:
                ax.text(0.5, 0.5, f"Error: {results[market_symbol]['error']}", 
                       ha='center', va='center', transform=ax.transAxes)
                ax.set_title(f"{market_symbol} - Error")
                continue
            
            # Fetch data for this market
            self.fetch_data(asset_symbol, market_symbol, start_date, end_date, interval)
            
            # Calculate returns
            asset_returns = self.calculate_returns(self.asset_data)
            market_returns = self.calculate_returns(self.market_data)
            
            # Align the data
            common_dates = asset_returns.index.intersection(market_returns.index)
            asset_returns = asset_returns[common_dates]
            market_returns = market_returns[common_dates]
            
            # Create scatter plot with different color than line
            scatter_color = 'lightblue' if i % 2 == 0 else 'lightgreen'
            ax.scatter(market_returns, asset_returns, alpha=0.6, s=30, color=scatter_color)
            
            # Add regression line with different color
            result = results[market_symbol]
            x_range = np.linspace(market_returns.min(), market_returns.max(), 100)
            y_range = result['alpha'] + result['beta'] * x_range
            line_color = colors[i % len(colors)]
            ax.plot(x_range, y_range, color=line_color, linewidth=2, 
                   label=f"Beta = {result['beta']:.3f}\nR² = {result['r_squared']:.3f}")
            
            ax.set_xlabel('Market Returns')
            ax.set_ylabel('Asset Returns')
            ax.set_title(f'{market_symbol} vs {asset_symbol}')
            ax.legend()
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.show()
    
    def print_summary(self, market_return: float = 0.10) -> None:
        """
        Print a formatted summary of CAPM analysis
        
        Parameters:
        -----------
        market_return : float
            Expected market return
        """
        summary = self.get_capm_summary(market_return)
        
        print("=" * 50)
        print("CAPM ANALYSIS SUMMARY")
        print("=" * 50)
        print(f"Beta Coefficient: {summary['beta']:.4f}")
        print(f"Alpha (Intercept): {summary['alpha']:.4f}")
        print(f"R-squared: {summary['r_squared']:.4f}")
        print(f"Risk-free Rate: {summary['risk_free_rate']:.2%}")
        print(f"Expected Market Return: {summary['market_return']:.2%}")
        print(f"Expected Asset Return: {summary['expected_return']:.2%}")
        print(f"Asset Risk Premium: {summary['risk_premium']:.2%}")
        print(f"Market Risk Premium: {summary['market_risk_premium']:.2%}")
        print("=" * 50)


def calculate_portfolio_beta(weights: list, betas: list) -> float:
    """
    Calculate portfolio beta from individual asset betas and weights
    
    Parameters:
    -----------
    weights : list
        List of portfolio weights (should sum to 1)
    betas : list
        List of individual asset betas
        
    Returns:
    --------
    float
        Portfolio beta
    """
    if len(weights) != len(betas):
        raise ValueError("Weights and betas lists must have the same length")
    
    if abs(sum(weights) - 1.0) > 0.001:
        raise ValueError("Weights must sum to 1.0")
    
    portfolio_beta = sum(w * b for w, b in zip(weights, betas))
    return portfolio_beta


def calculate_portfolio_return(weights: list, expected_returns: list) -> float:
    """
    Calculate portfolio expected return from individual asset returns and weights
    
    Parameters:
    -----------
    weights : list
        List of portfolio weights
    expected_returns : list
        List of individual asset expected returns
        
    Returns:
    --------
    float
        Portfolio expected return
    """
    if len(weights) != len(expected_returns):
        raise ValueError("Weights and returns lists must have the same length")
    
    portfolio_return = sum(w * r for w, r in zip(weights, expected_returns))
    return portfolio_return


class FailedMAAnalyzer:
    """
    Failed Merger & Acquisition Stock Impact Analyzer
    
    This class analyzes the stock price impact of failed acquisition deals
    on both acquirer and target companies.
    """
    
    def __init__(self):
        """Initialize the Failed M&A Analyzer with deal data and configuration"""
        # Hard-coded deal data - COMPLETE dataset with ALL deals
        self.deals = [
            {
                "acquirer": "Adobe", "acq_ticker": "ADBE",
                "target": "Figma", "target_ticker": None,
                "year": 2022, "value": "20B",
                "termination_date": "2023-12-18",
                "announced_date": "2022-09-15",
                "reason": "Antitrust pressure from DOJ and EU regulators"
            },
            {
                "acquirer": "NVIDIA", "acq_ticker": "NVDA",
                "target": "Arm Holdings", "target_ticker": None,
                "year": 2020, "value": "40B",
                "termination_date": "2022-02-08",
                "announced_date": "2020-09-13",
                "reason": "Regulatory hurdles in UK, US, and EU"
            },
            {
                "acquirer": "Lockheed Martin", "acq_ticker": "LMT",
                "target": "Aerojet Rocketdyne", "target_ticker": "AJRD",
                "year": 2020, "value": "4.4B",
                "termination_date": "2022-02-13",
                "announced_date": "2020-12-20",
                "reason": "Blocked by FTC due to competition concerns"
            },
            {
                "acquirer": "AT&T", "acq_ticker": "T",
                "target": "T-Mobile USA", "target_ticker": "TMUS",
                "year": 2011, "value": "39B",
                "termination_date": "2011-12-19",
                "announced_date": "2011-03-20",
                "reason": "DOJ antitrust lawsuit and FCC opposition"
            },
            {
                "acquirer": "GE", "acq_ticker": "GE",
                "target": "Honeywell", "target_ticker": "HON",
                "year": 2000, "value": "45B",
                "termination_date": "2001-10-03",
                "announced_date": "2000-10-22",
                "reason": "Blocked by EU antitrust regulators"
            },
            {
                "acquirer": "Pfizer", "acq_ticker": "PFE",
                "target": "Allergan", "target_ticker": "AGN",
                "year": 2015, "value": "160B",
                "termination_date": "2016-04-06",
                "announced_date": "2015-11-23",
                "reason": "US Treasury tax inversion crackdown"
            },
            {
                "acquirer": "Broadcom", "acq_ticker": "AVGO",
                "target": "Qualcomm", "target_ticker": "QCOM",
                "year": 2017, "value": "117B",
                "termination_date": "2018-03-14",
                "announced_date": "2017-11-06",
                "reason": "Blocked by Trump on national security grounds"
            },
            {
                "acquirer": "Aetna", "acq_ticker": "AET",
                "target": "Humana", "target_ticker": "HUM",
                "year": 2015, "value": "37B",
                "termination_date": "2017-02-14",
                "announced_date": "2015-07-03",
                "reason": "Blocked by federal judge for antitrust reasons"
            },
            {
                "acquirer": "Enel", "acq_ticker": "ENLAY",
                "target": "Endesa", "target_ticker": "ELE.MC",
                "year": 2007, "value": "43B",
                "termination_date": "2007-04-03",
                "announced_date": "2007-03-26",
                "reason": "Withdrawn after E.ON outbid"
            },
            {
                "acquirer": "Pilgrim's Pride", "acq_ticker": "PPC",
                "target": "Hillshire Brands", "target_ticker": "HSH",
                "year": 2014, "value": "6.4B",
                "termination_date": "2014-06-09",
                "announced_date": "2014-05-27",
                "reason": "Lost to Tyson's higher bid"
            },
            {
                "acquirer": "Comcast", "acq_ticker": "CMCSA",
                "target": "Fox", "target_ticker": "FOX",
                "year": 2018, "value": "65B",
                "termination_date": "2018-07-19",
                "announced_date": "2018-06-13",
                "reason": "Disney outbid and regulatory pressures"
            },
            {
                "acquirer": "IBM", "acq_ticker": "IBM",
                "target": "Sun Microsystems", "target_ticker": "JAVA",
                "year": 2009, "value": "7B",
                "termination_date": "2009-04-05",
                "announced_date": "2009-03-18",
                "reason": "Disagreement over price"
            },
            {
                "acquirer": "Deutsche Telekom", "acq_ticker": "DTEGY",
                "target": "Iliad", "target_ticker": "ILD.PA",
                "year": 2014, "value": "15B",
                "termination_date": "2014-10-13",
                "announced_date": "2014-07-31",
                "reason": "Rejected by DT board"
            },
            {
                "acquirer": "First Horizon", "acq_ticker": "FHN",
                "target": "TD Bank", "target_ticker": "TD",
                "year": 2022, "value": "13.4B",
                "termination_date": "2023-05-04",
                "announced_date": "2022-02-28",
                "reason": "Regulatory approval delays"
            },
            {
                "acquirer": "Kroger", "acq_ticker": "KR",
                "target": "Albertsons", "target_ticker": "ACI",
                "year": 2022, "value": "24.6B",
                "termination_date": "2024-12-11",
                "announced_date": "2022-10-14",
                "reason": "FTC and state AG lawsuits"
            },
            {
                "acquirer": "Yahoo", "acq_ticker": "YHOO",
                "target": "Microsoft", "target_ticker": "MSFT",
                "year": 2008, "value": "44.6B",
                "termination_date": "2008-02-11",
                "announced_date": "2008-02-01",
                "reason": "Rejected by Yahoo board"
            },
            {
                "acquirer": "BHP Billiton", "acq_ticker": "BHP",
                "target": "Rio Tinto", "target_ticker": "RIO",
                "year": 2008, "value": "147B",
                "termination_date": "2008-11-25",
                "announced_date": "2008-11-08",
                "reason": "Falling commodity prices, regulator pushback"
            },
            {
                "acquirer": "Sprint", "acq_ticker": "S",
                "target": "T-Mobile", "target_ticker": "TMUS",
                "year": 2018, "value": "32B",
                "termination_date": "2020-04-01",
                "announced_date": "2018-04-29",
                "reason": "DOJ and FCC opposition"
            },
            {
                "acquirer": "Ant Financial", "acq_ticker": None,
                "target": "MoneyGram", "target_ticker": "MGI",
                "year": 2017, "value": "1.2B",
                "termination_date": "2018-01-02",
                "announced_date": "2017-01-26",
                "reason": "Blocked by CFIUS"
            },
            {
                "acquirer": "Xerox", "acq_ticker": "XRX",
                "target": "HP Inc.", "target_ticker": "HPQ",
                "year": 2019, "value": "35B",
                "termination_date": "2020-03-31",
                "announced_date": "2019-11-05",
                "reason": "COVID-19 uncertainty, HP resistance"
            },
            {
                "acquirer": "Honeywell", "target_ticker": "HON",
                "target": "United Technologies", "acq_ticker": None,
                "year": 2016, "value": "90B",
                "termination_date": "2016-03-01",
                "announced_date": "2016-02-19",
                "reason": "Dropped discussions after regulatory hurdles and lack of engagement"
            },
            {
                "acquirer": "Comcast", "acq_ticker": "CMCSA",
                "target": "Time Warner Cable", "target_ticker": "TWX",
                "year": 2014, "value": "≈45B",
                "termination_date": "2015-04-24",
                "announced_date": "2014-02-13",
                "reason": "Withdrew after DOJ antitrust lawsuit threat"
            },
            {
                "acquirer": "Halliburton", "acq_ticker": "HAL",
                "target": "Baker Hughes", "target_ticker": "BKR",
                "year": 2014, "value": "≈34.6B",
                "termination_date": "2016-05-01",
                "announced_date": "2014-11-17",
                "reason": "Abandoned after U.S. DOJ sued to block merger"
            },
            {
                "acquirer": "BHP Billiton", "acq_ticker": "BHP",
                "target": "PotashCorp", "target_ticker": "POT",
                "year": 2010, "value": "40B",
                "termination_date": "2010-11-14",
                "announced_date": "2010-08-18",
                "reason": "Scrapped offer after investor/regulatory resistance"
            },
            {
                "acquirer": "NASDAQ OMX & IntercontinentalExchange", "acq_ticker": None,
                "target": "NYSE Euronext", "target_ticker": "NYX",
                "year": 2011, "value": "11B",
                "termination_date": "2011-05-16",
                "announced_date": "2011-04-01",
                "reason": "Abandoned after DOJ threatened antitrust suit"
            },
            {
                "acquirer": "Roche", "acq_ticker": "RHHBY",
                "target": "Illumina", "target_ticker": "ILMN",
                "year": 2012, "value": "6B",
                "termination_date": "2012-04-18",
                "announced_date": "2012-01-25",
                "reason": "Board rejected hostile bid as undervaluing the company"
            },
            {
                "acquirer": "Staples", "acq_ticker": "SPLS",
                "target": "Office Depot", "target_ticker": "ODP",
                "year": 2016, "value": "6B",
                "termination_date": "2016-05-16",
                "announced_date": "2015-02-04",
                "reason": "Terminated after FTC injunction, paid breakup fee"
            },
            {
                "acquirer": "Rite Aid", "acq_ticker": "RAD",
                "target": "Walgreens", "target_ticker": "WBA",
                "year": "2017", "value": "17B",
                "termination_date": "2017-06-29",
                "announced_date": "2015-10-27",
                "reason": "Antitrust from FTC"
            },
            {
                "acquirer": "Sanofi", "acq_ticker": "SNY",
                "target": "Medivation", "target_ticker": "MDVN",
                "year": "2016", "value": "9.3B",
                "termination_date": "2016-08-22",
                "announced_date": "2016-04-28",
                "reason": "Did not agree"
            },
            {
                "acquirer": "Mylan", "acq_ticker": "MYL",
                "target": "Perrigo", "target_ticker": "PRGO",
                "year": 2015, "value": "29B",
                "termination_date": "2015-10-13",
                "announced_date": "2015-04-06",
                "reason": "Perrigo said undervalued"
            },
            {
                "acquirer": "Sinclair", "acq_ticker": "SBGI",
                "target": "Tribune Media", "target_ticker": "TXA",
                "year": 2018, "value": "4B",
                "termination_date": "2018-08-09",
                "announced_date": "2017-05-08",
                "reason": "breach of agreement and expiration of end date"
            },
            {
                "acquirer": "Illumina", "acq_ticker": "ILMN",
                "target": "Pacific Biosciences", "target_ticker": "PACB",
                "year": 2018, "value": "1.2B",
                "termination_date": "2020-01-02",
                "announced_date": "2018-11-01",
                "reason": "FTC antitrust opposition"
            },
            {
                "acquirer": "Pfizer", "acq_ticker": "PFE",
                "target": "AstraZeneca", "target_ticker": "AZN",
                "year": 2014, "value": "116.0B",
                "termination_date": "2014-05-26",
                "announced_date": "2014-01-05",
                "reason": "Rejected by AZN board"
            },
            {
                "acquirer": "AbbVie", "acq_ticker": "ABBV",
                "target": "Shire", "target_ticker": "SHPG",
                "year": 2014, "value": "54.0B",
                "termination_date": "2014-10-20",
                "announced_date": "2014-07-18",
                "reason": "U.S. tax inversion law change"
            },
            {
                "acquirer": "GlobalWafers", "acq_ticker": "6488.TW",
                "target": "Siltronic", "target_ticker": "WAF.DE",
                "year": 2020, "value": "4.3B",
                "termination_date": "2022-02-01",
                "announced_date": "2020-12-09",
                "reason": "German regulatory block"
            },
            {
                "acquirer": "Intel", "acq_ticker": "INTC",
                "target": "Tower Semiconductor", "target_ticker": "TSEM",
                "year": 2022, "value": "5.4B",
                "termination_date": "2023-08-16",
                "announced_date": "2022-02-15",
                "reason": "Failed Chinese regulatory approval"
            },
            {
                "acquirer": "DirecTV", "acq_ticker": "T",
                "target": "Dish Network", "target_ticker": "DISH",
                "year": 2024, "value": "9.8B",
                "termination_date": "2024-11-22",
                "announced_date": "2024-09-30",
                "reason": "Antitrust concerns (repeated attempts)"
            },
            {
                "acquirer": "Visa", "acq_ticker": "V",
                "target": "Plaid", "target_ticker": "Private",
                "year": 2020, "value": "5.3B",
                "termination_date": "2021-01-12",
                "announced_date": "2020-01-13",
                "reason": "DOJ antitrust suit"
            },
            {
                "acquirer": "Aon", "acq_ticker": "AON",
                "target": "Willis Towers Watson", "target_ticker": "WTW",
                "year": 2020, "value": "30.0B",
                "termination_date": "2021-07-26",
                "announced_date": "2020-03-09",
                "reason": "DOJ filed antitrust lawsuit"
            },
            {
                "acquirer": "Zoom", "acq_ticker": "ZM",
                "target": "Five9", "target_ticker": "FIVN",
                "year": 2021, "value": "14.7B",
                "termination_date": "2021-09-30",
                "announced_date": "2021-07-18",
                "reason": "CFIUS concerns; shareholder rejection"
            },
            {
                "acquirer": "Qualcomm", "acq_ticker": "QCOM",
                "target": "NXP Semiconductors", "target_ticker": "NXPI",
                "year": 2016, "value": "44.0B",
                "termination_date": "2018-07-26",
                "announced_date": "2016-10-27",
                "reason": "Chinese regulators failed to approve"
            },
            {
                "acquirer": "Salesforce", "acq_ticker": "CRM",
                "target": "Twitter", "target_ticker": "Private",
                "year": 2016, "value": "20.0B",
                "termination_date": "2016-10-14",
                "announced_date": "2016-10-01",
                "reason": "Salesforce board & PR concerns"
            },
            {
                "acquirer": "Kraft Heinz", "acq_ticker": "KHC",
                "target": "Unilever", "target_ticker": "UL",
                "year": 2017, "value": "143.0B",
                "termination_date": "2017-02-19",
                "announced_date": "2017-02-17",
                "reason": "Bid rejected as undervaluing Unilever"
            },
            {
                "acquirer": "Thermo Fisher", "acq_ticker": "TMO",
                "target": "Qiagen", "target_ticker": "QGEN",
                "year": 2020, "value": "11.5B",
                "termination_date": "2020-08-13",
                "announced_date": "2020-03-03",
                "reason": "Shareholders rejected revised offer"
            },
            {
                "acquirer": "Microsoft", "acq_ticker": "MSFT",
                "target": "TikTok", "target_ticker": "Bytedance",
                "year": 2020, "value": "20.0B",
                "termination_date": "2020-09-13",
                "announced_date": "2020-08-02",
                "reason": "ByteDance chose Oracle/Walmart JV"
            },
            {
                "acquirer": "Amazon", "acq_ticker": "AMZN",
                "target": "iRobot", "target_ticker": "IRBT",
                "year": 2022, "value": "1.7B",
                "termination_date": "2024-01-29",
                "announced_date": "2022-08-02",
                "reason": "Blocked by EU competition regulators"
            },
            {
                "acquirer": "Sprint Corp.", "acq_ticker": None,
                "target": "MCI WorldCom", "target_ticker": None,
                "year": 1999, "value": "125.0B",
                "termination_date": "2000-07-13",
                "announced_date": "1999-10-05",
                "reason": "Blocked by EU regulators"
            },
            {
                "acquirer": "PPG Industries", "acq_ticker": None,
                "target": "AkzoNobel", "target_ticker": "AKZA.AS",
                "year": 2017, "value": "27.8B",
                "termination_date": "2017-06-01",
                "announced_date": "2017-03-09",
                "reason": "Board rejected multiple bids"
            },
            {
                "acquirer": "Emerson Electric", "acq_ticker": None,
                "target": "Rockwell Automation", "target_ticker": "ROK",
                "year": 2017, "value": "29.8B",
                "termination_date": "2017-11-28",
                "announced_date": "2017-10-31",
                "reason": "Rejected due to valuation concerns"
            },
            {
                "acquirer": "American Home Products", "acq_ticker": "AHP",
                "target": "Warner-Lambert", "target_ticker": "WLA",
                "year": 1999, "value": "75.0B",
                "termination_date": "2000-04-01",
                "announced_date": "1999-11-04",
                "reason": "Regulatory conflict; Pfizer intervened"
            },
            {
                "acquirer": "News Corp", "acq_ticker": "NWSA",
                "target": "BSkyB", "target_ticker": "BSY",
                "year": 2010, "value": "10.0B",
                "termination_date": "2011-07-13",
                "announced_date": "2010-06-15",
                "reason": "Phone-hacking scandal; UK blocked deal"
            },
            {
                "acquirer": "Excite / @Home", "acq_ticker": None,
                "target": "Excite@Home", "target_ticker": "ATHM",
                "year": 1999, "value": "7.0B",
                "termination_date": "2002-02-28",
                "announced_date": "1999-01-19",
                "reason": "Dot-com crash, strategy mismatch"
            },
            {
                "acquirer": "Sears", "acq_ticker": "SEE.HM",
                "target": "Kmart", "target_ticker": "KMRT",
                "year": 2004, "value": "11.0B",
                "termination_date": "2005-03-24",
                "announced_date": "2004-11-17",
                "reason": "Strategy failed; lack of reinvestment"
            },
            {
                "acquirer": "AOL", "acq_ticker": None,
                "target": "Netscape", "target_ticker": "NSCP",
                "year": 1998, "value": "10.0B",
                "termination_date": "1999-03-17",
                "announced_date": "1998-11-24",
                "reason": "Integration and market relevance failed"
            },
            {
                "acquirer": "Charter", "acq_ticker": None,
                "target": "Time Warner Cable", "target_ticker": "TWC",
                "year": 2015, "value": "45.2B",
                "termination_date": "2016-05-18",
                "announced_date": "2015-05-26",
                "reason": "Antitrust opposition from regulators"
            },
            {
                "acquirer": "Quaker Oats", "acq_ticker": "CAG",
                "target": "Snapple", "target_ticker": None,
                "year": 1994, "value": "1.7B",
                "termination_date": "1997-03-27",
                "announced_date": "1994-11-02",
                "reason": "Distribution mismatch; resold at loss"
            },
            {
                "acquirer": "France Télécom", "acq_ticker": None,
                "target": "TeliaSonera", "target_ticker": None,
                "year": 2008, "value": "40.0B",
                "termination_date": "2008-06-30",
                "announced_date": "2008-06-05",
                "reason": "Deal terms disagreement"
            },
            {
                "acquirer": "Baidu", "acq_ticker": "BIDU",
                "target": "YY Live", "target_ticker": "YY",
                "year": 2020, "value": "3.6B",
                "termination_date": "2024-01-01",
                "announced_date": "2020-11-16",
                "reason": "Regulatory concerns"
            },
            {
                "acquirer": "Spotify", "acq_ticker": "SPOT",
                "target": "Soundcloud", "target_ticker": "Private",
                "year": 2016, "value": "N/A",
                "termination_date": "2016-12-08",
                "announced_date": "2016-09-28",
                "reason": "Deal never finalized"
            },
            {
                "acquirer": "Alstom", "acq_ticker": None,
                "target": "Siemens Mobility", "target_ticker": "Division",
                "year": 2017, "value": "N/A",
                "termination_date": "2019-02-06",
                "announced_date": "2017-09-26",
                "reason": "Blocked by EU over competition in signaling and high speed rail sectors"
            },
            {
                "acquirer": "Chevron", "acq_ticker": "CVX",
                "target": "Anadarko Petroleum", "target_ticker": "APC",
                "year": 2019, "value": "34.0B",
                "termination_date": "2019-05-09",
                "announced_date": "2019-04-12",
                "reason": "Outbid by Occidental Petroleum"
            },
            {
                "acquirer": "Monsanto", "acq_ticker": "MON",
                "target": "Syngenta", "target_ticker": "SYT",
                "year": 2015, "value": "45.0B",
                "termination_date": "2015-08-26",
                "announced_date": "2015-04-30",
                "reason": "Syngenta rejected offer citing undervaluation and regulatory uncertainty"
            },
            {
                "acquirer": "SoftBank", "acq_ticker": "SFTBY",
                "target": "WeWork", "target_ticker": "now WEWKQ",
                "year": 2019, "value": "3.0B",
                "termination_date": "2020-04-02",
                "announced_date": "2019-10-22",
                "reason": "Deals condition unmet (regulatory approvals, China JV delays, etc)"
            },
            {
                "acquirer": "FujiFilm", "acq_ticker": "FUJIY",
                "target": "Xerox", "target_ticker": "XRX",
                "year": 2018, "value": "6.1B",
                "termination_date": "2018-05-13",
                "announced_date": "2018-01-31",
                "reason": "Audited financials not provided; accounting issues; shareholder opposition"
            },
            {
                "acquirer": "LeEco", "acq_ticker": "Chinese Firm",
                "target": "Vizio", "target_ticker": "VZIO",
                "year": 2016, "value": "2.0B",
                "termination_date": "2017-04-10",
                "announced_date": "2016-07-26",
                "reason": "Deal collapsed due to Chinese government restrictions on outbound investments"
            },
            {
                "acquirer": "Valeant Pharmaceuticals", "acq_ticker": "VRX - BHC",
                "target": "Allergan", "target_ticker": "AGN",
                "year": 2014, "value": "53.0B",
                "termination_date": "2014-11-17",
                "announced_date": "2014-04-22",
                "reason": "Hostile bid rejected by Allergan"
            },
            {
                "acquirer": "Akorn", "acq_ticker": "AKRXQ",
                "target": "Fresenius Medical Care", "target_ticker": "FME",
                "year": 2017, "value": "4.3B",
                "termination_date": "2018-04-22",
                "announced_date": "2017-04-24",
                "reason": "Deal terminated by Fresenius over accounting irregularities and disclosure concerns at Akorn"
            },
            {
                "acquirer": "JetBlue", "acq_ticker": "JBLU",
                "target": "Spirit Airlines", "target_ticker": "SAVE - delisted",
                "year": 2022, "value": "3.8B",
                "termination_date": "2024-03-04",
                "announced_date": "2022-02-07",
                "reason": "Deal blocked by U.S. judge due to antitrust concerns"
            },
            {
                "acquirer": "Anthem Inc.", "acq_ticker": "ANTM",
                "target": "Cigna Corp.", "target_ticker": "CI",
                "year": 2015, "value": "54.2B",
                "termination_date": "2017-02-14",
                "announced_date": "2015-07-24",
                "reason": "DOJ antitrust suit blocked the acquisition - Cigna terminated the agreement"
            },
            {
                "acquirer": "BHP Billiton", "acq_ticker": "BHP",
                "target": "Anglo American", "target_ticker": "AAL.L",
                "year": 2024, "value": "49.0B",
                "termination_date": "2024-05-29",
                "announced_date": "2024-05-22",
                "reason": "Target refused to extend deadline & concerns over deal structure"
            },
            {
                "acquirer": "Lucent", "acq_ticker": "LU",
                "target": "Alcatel", "target_ticker": None,
                "year": 2001, "value": "23.4B",
                "termination_date": "2001-05-29",
                "announced_date": "2001-05-29",
                "reason": None
            },
            {
                "acquirer": "Rogers Corporation", "acq_ticker": "ROG",
                "target": "DuPont", "target_ticker": "DD",
                "year": 2021, "value": "5.2B",
                "termination_date": "2022-11-01",
                "announced_date": "2021-11-02",
                "reason": "Unable to secure timely approval from Chinese regulators"
            },
            {
                "acquirer": "Shanghai DZH", "acq_ticker": "DZH",
                "target": "Xiangcai Securities", "target_ticker": "600095.SS",
                "year": 2014, "value": "1.46B",
                "termination_date": "2016-03-08",
                "announced_date": "2014-08-01",
                "reason": "CSRC investigation into disclosure violations led to termination"
            },
            {
                "acquirer": "Toronto-Dominion Bank", "acq_ticker": "TD",
                "target": "First Horizon", "target_ticker": "FHN",
                "year": 2022, "value": "13.4B",
                "termination_date": "2023-05-04",
                "announced_date": "2022-02-28",
                "reason": "Mutual termination over regulatory uncertainty in Canada and US"
            },
            {
                "acquirer": "BHP Billiton", "acq_ticker": "BHP",
                "target": "Potash Corporation", "target_ticker": "POT",
                "year": 2010, "value": "40.0B",
                "termination_date": "2010-10-13",
                "announced_date": "2010-08-16",
                "reason": "Bid rejected due to valuation and regulatory concerns"
            },
            {
                "acquirer": "Barclays PLC", "acq_ticker": "BCS",
                "target": "ABN AMRO", "target_ticker": "ABN.AS",
                "year": 2007, "value": "91.0B",
                "termination_date": "2007-10-05",
                "announced_date": "2007-04-23",
                "reason": "Deal called off due to market turmoil and valuation disagreements"
            },
            {
                "acquirer": "Willis Towers Watson", "acq_ticker": "WTW",
                "target": "Aon plc", "target_ticker": "AON",
                "year": 2020, "value": "30.0B",
                "termination_date": "2021-07-26",
                "announced_date": "2020-03-09",
                "reason": "Deal terminated due to regulatory pushback from EU and US"
            },
            {
                "acquirer": "Huiyuan Juice", "acq_ticker": None,
                "target": "Coca-Cola", "target_ticker": "KO",
                "year": 2008, "value": "2.4B",
                "termination_date": "2009-03-18",
                "announced_date": "2008-09-18",
                "reason": "Blocked by Chinese antitrust regulators"
            },
            {
                "acquirer": "Banco BPM", "acq_ticker": "BAMI.MI",
                "target": "UniCredit", "target_ticker": "UCG.MI",
                "year": 2024, "value": "17.0B",
                "termination_date": "2025-07-22",
                "announced_date": "2024-11-25",
                "reason": "Blocked by Chinese antitrust regulators"
            },
            {
                "acquirer": "Publicis Groupe", "acq_ticker": "PUB.PA",
                "target": "Omnicom Group", "target_ticker": "OMC",
                "year": 2013, "value": "35.0B",
                "termination_date": "2014-05-08",
                "announced_date": "2013-07-28",
                "reason": "Governance conflict, cultural clash, tax complexity"
            },
            {
                "acquirer": "U.S. Steel", "acq_ticker": "X",
                "target": "Nippon Steel", "target_ticker": None,
                "year": 2023, "value": "14.9B",
                "termination_date": "2025-01-03",
                "announced_date": "2023-12-18",
                "reason": "U.S. executive order blocked over national security"
            },
            {
                "acquirer": "AppLovin", "acq_ticker": "APP",
                "target": "Orient Hontai Capital", "target_ticker": None,
                "year": 2016, "value": "1.4B",
                "termination_date": "2017-11-21",
                "announced_date": "2016-09-26",
                "reason": "CFIUS blocked over national security/data privacy concerns"
            },
            {
                "acquirer": "Unocal Corp.", "acq_ticker": "UCL",
                "target": "CNOOC Ltd.", "target_ticker": "0883.HK",
                "year": 2005, "value": "18.5B",
                "termination_date": "2005-08-02",
                "announced_date": "2005-06-22",
                "reason": "US political opposition and national security"
            },
            {
                "acquirer": "Lattice Semiconductor", "acq_ticker": "LSCC",
                "target": "Canyon Bridge Capital Partners", "target_ticker": None,
                "year": 2016, "value": "1.3B",
                "termination_date": "2017-09-13",
                "announced_date": "2016-11-03",
                "reason": "CFIUS blocked on national security grounds"
            },
            {
                "acquirer": "Philips", "acq_ticker": "PHG",
                "target": "Go Scale Capital", "target_ticker": None,
                "year": 2015, "value": "3.3B",
                "termination_date": "2016-01-22",
                "announced_date": "2015-03-31",
                "reason": "CFIUS blocked over national security concerns"
            },
            {
                "acquirer": "Aixtron", "acq_ticker": "AIXG",
                "target": "Fujian Grand Chip Investment Fund", "target_ticker": None,
                "year": 2016, "value": "752M",
                "termination_date": "2016-12-02",
                "announced_date": "2016-05-23",
                "reason": "CFIUS had national security concerns over advanced semiconductor technology under President Obama"
            },
            {
                "acquirer": "Seven & i Holdings", "acq_ticker": "SVNDY",
                "target": "Alimentation Couche-Tard Inc.", "target_ticker": "ATD.TO",
                "year": 2024, "value": "46.0B",
                "termination_date": "2025-07-16",
                "announced_date": "2024-08-10",
                "reason": "Resistance from founding family; lack of engagement; strategic opposition"
            },
            {
                "acquirer": "Micron Technology", "acq_ticker": "MU",
                "target": "Tsinghua Unigroup", "target_ticker": None,
                "year": 2015, "value": "23.0B",
                "termination_date": "2016-02-24",
                "announced_date": "2015-07-13",
                "reason": "CFIUS concerns over national security and advanced semiconductor technology"
            },
            {
                "acquirer": "Opera Software", "acq_ticker": "OPRA",
                "target": "Qihoo 360", "target_ticker": "QIHU",
                "year": 2016, "value": "1.2B",
                "termination_date": "2016-07-18",
                "announced_date": "2016-02-10",
                "reason": "Regulatory concerns and shareholder opposition blocked the deal"
            },
            {
                "acquirer": "Inseego", "acq_ticker": "INSG",
                "target": "TCL Industries", "target_ticker": "TCLHF",
                "year": 2016, "value": "50M",
                "termination_date": "2017-06-05",
                "announced_date": "2016-09-21",
                "reason": "CFIUS delays and regulatory uncertainty"
            },
            {
                "acquirer": "Fairchild", "acq_ticker": "FCS",
                "target": "China Resources/Hua Capital", "target_ticker": None,
                "year": 2015, "value": "2.46B",
                "termination_date": "2016-02-16",
                "announced_date": "2015-12-08",
                "reason": "Insufficient CFIUS protection - rejected"
            },
            {
                "acquirer": "Sourcefire", "acq_ticker": "FIRE",
                "target": "Check Point Software Technologies", "target_ticker": "CHKP",
                "year": 2005, "value": "225M",
                "termination_date": "2006-03-23",
                "announced_date": "2005-10-05",
                "reason": "Security concerns over intrusion detection tech"
            },
            {
                "acquirer": "Lattice Semiconductor", "acq_ticker": "LSCC",
                "target": "Canyon Bridge", "target_ticker": None,
                "year": 2016, "value": "1.3B",
                "termination_date": "2017-09-13",
                "announced_date": "2016-11-03",
                "reason": "CFIUS national security concerns"
            },
            {
                "acquirer": "China National Offshore Oil Corp", "acq_ticker": "0883.HK",
                "target": "Unocal Corp", "target_ticker": "UCL",
                "year": 2005, "value": "18.5B",
                "termination_date": "2005-08-02",
                "announced_date": "2005-06-23",
                "reason": "U.S. Government national security block"
            },
            {
                "acquirer": "Coherent", "acq_ticker": "COHR",
                "target": "Lumentum Holdings", "target_ticker": "LITE",
                "year": 2021, "value": "6.6B",
                "termination_date": "2021-03-25",
                "announced_date": "2021-01-19",
                "reason": "Coherent accepted a higher competing bid from another company"
            },
            {
                "acquirer": "LyondellBasell Industries", "acq_ticker": "LYB",
                "target": "Reliance Industries", "target_ticker": "RIL",
                "year": 2009, "value": "14.5B",
                "termination_date": "2010-03-15",
                "announced_date": "2009-11-21",
                "reason": "LyondellBasell's board rejected the offer - saying that their company was superior"
            },
            {
                "acquirer": "Embraer S.A.", "acq_ticker": "ERJ",
                "target": "Boeing Co", "target_ticker": "BA",
                "year": 2018, "value": "4.2B",
                "termination_date": "2020-04-24",
                "announced_date": "2018-07-05",
                "reason": "Covid-19 pandemic due diligence"
            },
            {
                "acquirer": "TechPrecision Corporation", "acq_ticker": "TPCS",
                "target": "Votaw Precision Technologies", "target_ticker": None,
                "year": 2023, "value": "85M",
                "termination_date": "2024-04-02",
                "announced_date": "2023-11-22",
                "reason": "TechPrecision withdrew the offer"
            },
            {
                "acquirer": "Illumina", "acq_ticker": "ILMN",
                "target": "Roche Holding AG", "target_ticker": "ROG",
                "year": 2012, "value": "6.8B",
                "termination_date": "2012-04-18",
                "announced_date": "2012-01-27",
                "reason": "Hostile offer rejected by board/shareholder"
            }
        ]
        
        # Configurable date windows
        self.short_windows = [1, 3, 7]  # days
        self.long_windows = [30, 90, 180]  # days
    
    def analyze_deal_stock_impact(self, deal):
        """
        Analyze stock price impact for a single failed deal
        
        Parameters:
        -----------
        deal : dict
            Deal information dictionary
            
        Returns:
        --------
        list
            List of analysis results for acquirer and target
        """
        results = []
        tickers = [deal["acq_ticker"], deal["target_ticker"]]
        
        for role, ticker in zip(["Acquirer", "Target"], tickers):
            if not ticker:
                results.append({
                    "Company": deal[role.lower()],
                    "Role": role,
                    "Ticker": "Private/Unavailable",
                    "Announced Date": deal.get("announced_date", "N/A"),
                    "Termination Date": deal.get("termination_date", "N/A"),
                    "1d": "N/A",
                    "3d": "N/A", 
                    "7d": "N/A",
                    "30d": "N/A",
                    "90d": "N/A",
                    "180d": "N/A"
                })
                continue

            try:
                termination_date_obj = datetime.strptime(deal["termination_date"], "%Y-%m-%d")
                data = yf.download(ticker,
                                   start=(termination_date_obj - timedelta(days=200)).strftime("%Y-%m-%d"),
                                   end=(termination_date_obj + timedelta(days=200)).strftime("%Y-%m-%d"),
                                   progress=False)
                if data.empty:
                    raise ValueError("No price data")

                row = {
                    "Company": deal.get(role.lower(), "Unknown"),
                    "Role": role,
                    "Ticker": ticker,
                    "Announced Date": deal.get("announced_date", "N/A"),
                    "Termination Date": deal.get("termination_date", "N/A")
                }

                # Short-term percentage changes
                for days in self.short_windows:
                    before = data.loc[:termination_date_obj].iloc[-1]["Close"]
                    after_date = termination_date_obj + timedelta(days=days)
                    after_data = data.loc[data.index >= after_date]
                    if after_data.empty:
                        row[f"{days}d"] = "No data"
                    else:
                        after = after_data.iloc[0]["Close"]
                        row[f"{days}d"] = round((after - before) / before * 100, 2)

                # Long-term percentage changes
                for days in self.long_windows:
                    after_date = termination_date_obj + timedelta(days=days)
                    after_data = data.loc[data.index >= after_date]
                    if after_data.empty:
                        row[f"{days}d"] = "No data"
                    else:
                        after = after_data.iloc[0]["Close"]
                        row[f"{days}d"] = round((after - before) / before * 100, 2)

                results.append(row)

                # ANNOUNCED IMPACT ANALYSIS
                if "announced_date" in deal and deal["announced_date"]:
                    try:
                        announced_date = datetime.strptime(deal["announced_date"], "%Y-%m-%d")
                        announce_data = yf.download(
                            ticker,
                            start=(announced_date - timedelta(days=200)).strftime("%Y-%m-%d"),
                            end=(announced_date + timedelta(days=200)).strftime("%Y-%m-%d"),
                            progress=False
                        )

                        announce_row = {
                            "Company": deal.get(role.lower(), "Unknown"),
                            "Role": role,
                            "Ticker": ticker,
                            "Announced Date": deal.get("announced_date", "N/A"),
                            "Termination Date": deal.get("termination_date", "N/A"),
                            "Event": "Announcement"
                        }

                        if not announce_data.empty:
                            for days in self.short_windows:
                                before = announce_data.loc[:announced_date].iloc[-1]["Close"]
                                after_date = announced_date + timedelta(days=days)
                                after_data = announce_data.loc[announce_data.index >= after_date]
                                if after_data.empty:
                                    announce_row[f"A_{days}d"] = "No data"
                                else:
                                    after = after_data.iloc[0]["Close"]
                                    announce_row[f"A_{days}d"] = round((after - before) / before * 100, 2)

                            for days in self.long_windows:
                                after_date = announced_date + timedelta(days=days)
                                after_data = announce_data.loc[announce_data.index >= after_date]
                                if after_data.empty:
                                    announce_row[f"A_{days}d"] = "No data"
                                else:
                                    after = after_data.iloc[0]["Close"]
                                    announce_row[f"A_{days}d"] = round((after - before) / before * 100, 2)
                        else:
                            for days in self.short_windows + self.long_windows:
                                announce_row[f"A_{days}d"] = "No price data"

                        results.append(announce_row)

                    except Exception as e:
                        announce_row = {
                            "Company": deal.get(role.lower(), "Unknown"),
                            "Role": role,
                            "Ticker": ticker,
                            "Error": str(e)
                        }
                        results.append(announce_row)

            except Exception as e:
                results.append({
                    "Company": deal.get(role.lower(), "Unknown"),
                    "Role": role,
                    "Ticker": ticker,
                    "Error": str(e)
                })

        return results
    
    def run_analysis(self, export_to_excel: bool = True, filename: str = "Failed_MA_Stock_Impact_Report.xlsx"):
        """
        Run the complete failed M&A analysis
        
        Parameters:
        -----------
        export_to_excel : bool
            Whether to export results to Excel file
        filename : str
            Name of the Excel file to save
        """
        print("🔍 Starting Failed M&A Stock Impact Analysis...")
        print(f"📊 Analyzing {len(self.deals)} failed deals...")
        
        all_results = []
        for i, deal in enumerate(self.deals, 1):
            print(f"Processing deal {i}/{len(self.deals)}: {deal['acquirer']} → {deal['target']}")
            results = self.analyze_deal_stock_impact(deal)
            all_results.extend(results)
        
        # Create DataFrame
        df = pd.DataFrame(all_results)
        
        if export_to_excel:
            df.to_excel(filename, index=False)
            print(f"✅ Analysis complete. Excel saved as: {filename}")
        
        # Print summary statistics
        self.print_summary_statistics(df)
        
        return df
    
    def print_summary_statistics(self, df):
        """
        Print summary statistics of the analysis
        
        Parameters:
        -----------
        df : pd.DataFrame
            Analysis results DataFrame
        """
        print("\n" + "="*60)
        print("FAILED M&A STOCK IMPACT SUMMARY STATISTICS")
        print("="*60)
        
        # Filter out rows with errors or N/A values
        numeric_columns = ['1d', '3d', '7d', '30d', '90d', '180d']
        
        for col in numeric_columns:
            if col in df.columns:
                valid_data = pd.to_numeric(df[col], errors='coerce').dropna()
                if len(valid_data) > 0:
                    print(f"\n{col.upper()} Changes:")
                    print(f"  Mean: {valid_data.mean():.2f}%")
                    print(f"  Median: {valid_data.median():.2f}%")
                    print(f"  Std Dev: {valid_data.std():.2f}%")
                    print(f"  Min: {valid_data.min():.2f}%")
                    print(f"  Max: {valid_data.max():.2f}%")
                    print(f"  Count: {len(valid_data)} valid observations")
        
        # Role-based analysis
        if 'Role' in df.columns:
            print(f"\nRole Distribution:")
            role_counts = df['Role'].value_counts()
            for role, count in role_counts.items():
                print(f"  {role}: {count} companies")
        
        print("="*60)
    
    def run_capm_analysis(self, export_to_excel: bool = True, filename: str = "Comprehensive_Failed_MA_CAPM_Analysis.xlsx"):
        """
        Run comprehensive CAPM analysis for all failed M&A deals
        
        This method calculates abnormal returns using CAPM model with both S&P 500 and VTI
        as market benchmarks for all companies in the comprehensive dataset.
        
        Parameters:
        -----------
        export_to_excel : bool
            Whether to export results to Excel file
        filename : str
            Name of the Excel file to save
            
        Returns:
        --------
        pd.DataFrame
            CAPM analysis results
        """
        print("🔍 Starting Comprehensive CAPM Analysis for Failed M&A Deals...")
        print("=" * 80)
        print(f"📊 Analyzing {len(self.deals)} failed deals with CAPM model")
        print("📈 Using both S&P 500 (^GSPC) and VTI as market benchmarks")
        print("📅 Including time windows: 1-3-7 days and 1-3-6 months")
        print("=" * 80)
        
        # Initialize CAPM calculator
        capm = CAPM(risk_free_rate=0.02)
        
        # Store all CAPM analysis results
        capm_results = []
        
        # Process each deal
        for i, deal in enumerate(self.deals, 1):
            print(f"\nProcessing deal {i}/{len(self.deals)}: {deal['acquirer']} → {deal['target']}")
            
            # Process acquirer
            if deal["acq_ticker"] and deal["acq_ticker"] not in [None, "Private", "Private/Unavailable"]:
                try:
                    ticker = deal["acq_ticker"]
                    failure_date = deal["termination_date"]
                    
                    print(f"  Analyzing acquirer: {ticker} ({deal['acquirer']})")
                    
                    # Get beta from CAPM analysis for both markets
                    beta_results = capm.calculate_multi_market_beta(ticker, ["^GSPC", "VTI"], 
                                                                  start_date="2020-01-01", 
                                                                  interval="1wk")
                    
                    # Process S&P 500 results
                    if "^GSPC" in beta_results and "error" not in beta_results["^GSPC"]:
                        sp500_beta = beta_results["^GSPC"]["beta"]
                        sp500_expected_return = 0.02 + sp500_beta * (0.10 - 0.02)  # Risk-free rate = 2%
                        
                        # Calculate actual returns around failure date
                        failure_dt = datetime.strptime(failure_date, "%Y-%m-%d")
                        
                        # Get stock data around failure date
                        stock_data = yf.download(ticker, 
                                               start=(failure_dt - timedelta(days=30)).strftime("%Y-%m-%d"),
                                               end=(failure_dt + timedelta(days=30)).strftime("%Y-%m-%d"), 
                                               progress=False)
                        
                        # Get S&P 500 market data
                        sp500_data = yf.download("^GSPC", 
                                               start=(failure_dt - timedelta(days=30)).strftime("%Y-%m-%d"),
                                               end=(failure_dt + timedelta(days=30)).strftime("%Y-%m-%d"), 
                                               progress=False)
                        
                        if not stock_data.empty and not sp500_data.empty:
                            # Calculate returns for all time windows
                            stock_before = stock_data.loc[:failure_dt].iloc[-1]["Close"]
                            
                            # Process short-term windows (1, 3, 7 days)
                            for days in self.short_windows:
                                after_date = failure_dt + timedelta(days=days)
                                after_data = stock_data.loc[stock_data.index >= after_date]
                                if not after_data.empty:
                                    stock_after = after_data.iloc[0]["Close"]
                                    actual_return = ((stock_after - stock_before) / stock_before) * 100
                                    
                                    # Get market data for same period
                                    sp500_after_data = sp500_data.loc[sp500_data.index >= after_date]
                                    if not sp500_after_data.empty:
                                        sp500_before = sp500_data.loc[:failure_dt].iloc[-1]["Close"]
                                        sp500_after = sp500_after_data.iloc[0]["Close"]
                                        sp500_return = ((sp500_after - sp500_before) / sp500_before) * 100
                                        
                                        # Calculate CAPM abnormal return
                                        abnormal_return = actual_return - (sp500_expected_return * 100)
                                        
                                        # Store S&P 500 results for this time window
                                        capm_results.append({
                                            "Stock Ticker": ticker,
                                            "Company": deal["acquirer"],
                                            "Role": "Acquirer",
                                            "Deal": f"{deal['acquirer']} → {deal['target']}",
                                            "Failure Date": failure_date,
                                            "Deal Value": deal["value"],
                                            "Market Benchmark": "S&P 500 (^GSPC) - Large Cap US Stocks",
                                            "Time Window": f"{days} days",
                                            "Beta": sp500_beta,
                                            "Expected Return (CAPM)": sp500_expected_return * 100,
                                            "Actual Return": actual_return,
                                            "Abnormal Return": abnormal_return,
                                            "Market Return": sp500_return
                                        })
                            
                            # Process long-term windows (30, 90, 180 days)
                            for days in self.long_windows:
                                after_date = failure_dt + timedelta(days=days)
                                after_data = stock_data.loc[stock_data.index >= after_date]
                                if not after_data.empty:
                                    stock_after = after_data.iloc[0]["Close"]
                                    actual_return = ((stock_after - stock_before) / stock_before) * 100
                                    
                                    # Get market data for same period
                                    sp500_after_data = sp500_data.loc[sp500_data.index >= after_date]
                                    if not sp500_after_data.empty:
                                        sp500_before = sp500_data.loc[:failure_dt].iloc[-1]["Close"]
                                        sp500_after = sp500_after_data.iloc[0]["Close"]
                                        sp500_return = ((sp500_after - sp500_before) / sp500_before) * 100
                                        
                                        # Calculate CAPM abnormal return
                                        abnormal_return = actual_return - (sp500_expected_return * 100)
                                        
                                        # Store S&P 500 results for this time window
                                        capm_results.append({
                                            "Stock Ticker": ticker,
                                            "Company": deal["acquirer"],
                                            "Role": "Acquirer",
                                            "Deal": f"{deal['acquirer']} → {deal['target']}",
                                            "Failure Date": failure_date,
                                            "Deal Value": deal["value"],
                                            "Market Benchmark": "S&P 500 (^GSPC) - Large Cap US Stocks",
                                            "Time Window": f"{days} days",
                                            "Beta": sp500_beta,
                                            "Expected Return (CAPM)": sp500_expected_return * 100,
                                            "Actual Return": actual_return,
                                            "Abnormal Return": abnormal_return,
                                            "Market Return": sp500_return
                                        })
                    
                    # Process VTI results
                    if "VTI" in beta_results and "error" not in beta_results["VTI"]:
                        vti_beta = beta_results["VTI"]["beta"]
                        vti_expected_return = 0.02 + vti_beta * (0.10 - 0.02)  # Risk-free rate = 2%
                        
                        # Calculate actual returns around failure date
                        failure_dt = datetime.strptime(failure_date, "%Y-%m-%d")
                        
                        # Get stock data around failure date
                        stock_data = yf.download(ticker, 
                                               start=(failure_dt - timedelta(days=30)).strftime("%Y-%m-%d"),
                                               end=(failure_dt + timedelta(days=30)).strftime("%Y-%m-%d"), 
                                               progress=False)
                        
                        # Get VTI market data
                        vti_data = yf.download("VTI", 
                                             start=(failure_dt - timedelta(days=30)).strftime("%Y-%m-%d"),
                                             end=(failure_dt + timedelta(days=30)).strftime("%Y-%m-%d"), 
                                             progress=False)
                        
                        if not stock_data.empty and not vti_data.empty:
                            # Calculate returns for all time windows
                            stock_before = stock_data.loc[:failure_dt].iloc[-1]["Close"]
                            
                            # Process short-term windows (1, 3, 7 days)
                            for days in self.short_windows:
                                after_date = failure_dt + timedelta(days=days)
                                after_data = stock_data.loc[stock_data.index >= after_date]
                                if not after_data.empty:
                                    stock_after = after_data.iloc[0]["Close"]
                                    actual_return = ((stock_after - stock_before) / stock_before) * 100
                                    
                                    # Get market data for same period
                                    vti_after_data = vti_data.loc[vti_data.index >= after_date]
                                    if not vti_after_data.empty:
                                        vti_before = vti_data.loc[:failure_dt].iloc[-1]["Close"]
                                        vti_after = vti_after_data.iloc[0]["Close"]
                                        vti_return = ((vti_after - vti_before) / vti_before) * 100
                                        
                                        # Calculate CAPM abnormal return
                                        abnormal_return = actual_return - (vti_expected_return * 100)
                                        
                                        # Store VTI results for this time window
                                        capm_results.append({
                                            "Stock Ticker": ticker,
                                            "Company": deal["acquirer"],
                                            "Role": "Acquirer",
                                            "Deal": f"{deal['acquirer']} → {deal['target']}",
                                            "Failure Date": failure_date,
                                            "Deal Value": deal["value"],
                                            "Market Benchmark": "VTI - Total US Stock Market ETF",
                                            "Time Window": f"{days} days",
                                            "Beta": vti_beta,
                                            "Expected Return (CAPM)": vti_expected_return * 100,
                                            "Actual Return": actual_return,
                                            "Abnormal Return": abnormal_return,
                                            "Market Return": vti_return
                                        })
                            
                            # Process long-term windows (30, 90, 180 days)
                            for days in self.long_windows:
                                after_date = failure_dt + timedelta(days=days)
                                after_data = stock_data.loc[stock_data.index >= after_date]
                                if not after_data.empty:
                                    stock_after = after_data.iloc[0]["Close"]
                                    actual_return = ((stock_after - stock_before) / stock_before) * 100
                                    
                                    # Get market data for same period
                                    vti_after_data = vti_data.loc[vti_data.index >= after_date]
                                    if not vti_after_data.empty:
                                        vti_before = vti_data.loc[:failure_dt].iloc[-1]["Close"]
                                        vti_after = vti_after_data.iloc[0]["Close"]
                                        vti_return = ((vti_after - vti_before) / vti_before) * 100
                                        
                                        # Calculate CAPM abnormal return
                                        abnormal_return = actual_return - (vti_expected_return * 100)
                                        
                                        # Store VTI results for this time window
                                        capm_results.append({
                                            "Stock Ticker": ticker,
                                            "Company": deal["acquirer"],
                                            "Role": "Acquirer",
                                            "Deal": f"{deal['acquirer']} → {deal['target']}",
                                            "Failure Date": failure_date,
                                            "Deal Value": deal["value"],
                                            "Market Benchmark": "VTI - Total US Stock Market ETF",
                                            "Time Window": f"{days} days",
                                            "Beta": vti_beta,
                                            "Expected Return (CAPM)": vti_expected_return * 100,
                                            "Actual Return": actual_return,
                                            "Abnormal Return": abnormal_return,
                                            "Market Return": vti_return
                                        })
                    
                except Exception as e:
                    print(f"    Error processing acquirer {deal['acq_ticker']}: {str(e)}")
            
            # Process target
            if deal["target_ticker"] and deal["target_ticker"] not in [None, "Private", "Private/Unavailable"]:
                try:
                    ticker = deal["target_ticker"]
                    failure_date = deal["termination_date"]
                    
                    print(f"  Analyzing target: {ticker} ({deal['target']})")
                    
                    # Get beta from CAPM analysis for both markets
                    beta_results = capm.calculate_multi_market_beta(ticker, ["^GSPC", "VTI"], 
                                                                  start_date="2020-01-01", 
                                                                  interval="1wk")
                    
                    # Process S&P 500 results
                    if "^GSPC" in beta_results and "error" not in beta_results["^GSPC"]:
                        sp500_beta = beta_results["^GSPC"]["beta"]
                        sp500_expected_return = 0.02 + sp500_beta * (0.10 - 0.02)  # Risk-free rate = 2%
                        
                        # Calculate actual returns around failure date
                        failure_dt = datetime.strptime(failure_date, "%Y-%m-%d")
                        
                        # Get stock data around failure date
                        stock_data = yf.download(ticker, 
                                               start=(failure_dt - timedelta(days=30)).strftime("%Y-%m-%d"),
                                               end=(failure_dt + timedelta(days=30)).strftime("%Y-%m-%d"), 
                                               progress=False)
                        
                        # Get S&P 500 market data
                        sp500_data = yf.download("^GSPC", 
                                               start=(failure_dt - timedelta(days=30)).strftime("%Y-%m-%d"),
                                               end=(failure_dt + timedelta(days=30)).strftime("%Y-%m-%d"), 
                                               progress=False)
                        
                        if not stock_data.empty and not sp500_data.empty:
                            # Calculate returns
                            stock_before = stock_data.loc[:failure_dt].iloc[-1]["Close"]
                            stock_after = stock_data.loc[stock_data.index > failure_dt].iloc[0]["Close"]
                            actual_return = ((stock_after - stock_before) / stock_before) * 100
                            
                            sp500_before = sp500_data.loc[:failure_dt].iloc[-1]["Close"]
                            sp500_after = sp500_data.loc[sp500_data.index > failure_dt].iloc[0]["Close"]
                            sp500_return = ((sp500_after - sp500_before) / sp500_before) * 100
                            
                            # Calculate abnormal return
                            abnormal_return = actual_return - (sp500_expected_return * 100)
                            
                            # Store S&P 500 results
                            capm_results.append({
                                "Stock Ticker": ticker,
                                "Company": deal["target"],
                                "Role": "Target",
                                "Deal": f"{deal['acquirer']} → {deal['target']}",
                                "Failure Date": failure_date,
                                "Deal Value": deal["value"],
                                "Market Benchmark": "S&P 500 (^GSPC) - Large Cap US Stocks",
                                "Beta": sp500_beta,
                                "Expected Return (CAPM)": sp500_expected_return * 100,
                                "Actual Return (post-failure)": actual_return,
                                "Abnormal Return": abnormal_return,
                                "Market Return": sp500_return
                            })
                    
                    # Process VTI results
                    if "VTI" in beta_results and "error" not in beta_results["VTI"]:
                        vti_beta = beta_results["VTI"]["beta"]
                        vti_expected_return = 0.02 + vti_beta * (0.10 - 0.02)  # Risk-free rate = 2%
                        
                        # Calculate actual returns around failure date
                        failure_dt = datetime.strptime(failure_date, "%Y-%m-%d")
                        
                        # Get stock data around failure date
                        stock_data = yf.download(ticker, 
                                               start=(failure_dt - timedelta(days=30)).strftime("%Y-%m-%d"),
                                               end=(failure_dt + timedelta(days=30)).strftime("%Y-%m-%d"), 
                                               progress=False)
                        
                        # Get VTI market data
                        vti_data = yf.download("VTI", 
                                             start=(failure_dt - timedelta(days=30)).strftime("%Y-%m-%d"),
                                             end=(failure_dt + timedelta(days=30)).strftime("%Y-%m-%d"), 
                                             progress=False)
                        
                        if not stock_data.empty and not vti_data.empty:
                            # Calculate returns
                            stock_before = stock_data.loc[:failure_dt].iloc[-1]["Close"]
                            stock_after = stock_data.loc[stock_data.index > failure_dt].iloc[0]["Close"]
                            actual_return = ((stock_after - stock_before) / stock_before) * 100
                            
                            vti_before = vti_data.loc[:failure_dt].iloc[-1]["Close"]
                            vti_after = vti_data.loc[vti_data.index > failure_dt].iloc[0]["Close"]
                            vti_return = ((vti_after - vti_before) / vti_before) * 100
                            
                            # Calculate abnormal return
                            abnormal_return = actual_return - (vti_expected_return * 100)
                            
                            # Store VTI results
                            capm_results.append({
                                "Stock Ticker": ticker,
                                "Company": deal["target"],
                                "Role": "Target",
                                "Deal": f"{deal['acquirer']} → {deal['target']}",
                                "Failure Date": failure_date,
                                "Deal Value": deal["value"],
                                "Market Benchmark": "VTI - Total US Stock Market ETF",
                                "Beta": vti_beta,
                                "Expected Return (CAPM)": vti_expected_return * 100,
                                "Actual Return (post-failure)": actual_return,
                                "Abnormal Return": abnormal_return,
                                "Market Return": vti_return
                            })
                    
                except Exception as e:
                    print(f"    Error processing target {deal['target_ticker']}: {str(e)}")
        
        # Create DataFrame and save results
        if capm_results:
            capm_df = pd.DataFrame(capm_results)
            
            if export_to_excel:
                capm_df.to_excel(filename, index=False)
                print(f"\n✅ Comprehensive CAPM analysis saved to: {filename}")
            
            # Print comprehensive summary statistics
            self.print_capm_summary_statistics(capm_df)
            
            return capm_df
        else:
            print("\n❌ No CAPM analysis results generated")
            return pd.DataFrame()
    
    def print_capm_summary_statistics(self, df):
        """
        Print comprehensive CAPM analysis summary statistics
        
        Parameters:
        -----------
        df : pd.DataFrame
            CAPM analysis results DataFrame
        """
        print("\n" + "=" * 80)
        print("COMPREHENSIVE CAPM ANALYSIS SUMMARY STATISTICS")
        print("=" * 80)
        
        print(f"\n📊 Total observations: {len(df)}")
        print(f"🏢 Unique companies: {df['Stock Ticker'].nunique()}")
        print(f"📋 Roles analyzed:")
        role_counts = df['Role'].value_counts()
        for role, count in role_counts.items():
            print(f"  {role}: {count} observations")
        
        print(f"\n📈 Market benchmarks used:")
        benchmark_counts = df['Market Benchmark'].value_counts()
        for benchmark, count in benchmark_counts.items():
            print(f"  {benchmark}: {count} observations")
        
        # Overall abnormal return statistics
        print(f"\n🎯 Overall Abnormal Return Statistics:")
        print(f"  Mean: {df['Abnormal Return'].mean():.2f}%")
        print(f"  Median: {df['Abnormal Return'].median():.2f}%")
        print(f"  Std Dev: {df['Abnormal Return'].std():.2f}%")
        print(f"  Min: {df['Abnormal Return'].min():.2f}%")
        print(f"  Max: {df['Abnormal Return'].max():.2f}%")
        
        # Statistics by market benchmark
        for benchmark in df['Market Benchmark'].unique():
            benchmark_data = df[df['Market Benchmark'] == benchmark]
            print(f"\n📊 {benchmark} Benchmark Statistics:")
            print(f"  Mean Abnormal Return: {benchmark_data['Abnormal Return'].mean():.2f}%")
            print(f"  Median Abnormal Return: {benchmark_data['Abnormal Return'].median():.2f}%")
            print(f"  Mean Beta: {benchmark_data['Beta'].mean():.3f}")
            print(f"  Mean Actual Return: {benchmark_data['Actual Return (post-failure)'].mean():.2f}%")
            print(f"  Mean Market Return: {benchmark_data['Market Return'].mean():.2f}%")
        
        # Statistics by role
        for role in df['Role'].unique():
            role_data = df[df['Role'] == role]
            print(f"\n🎭 {role} Statistics:")
            print(f"  Mean Abnormal Return: {role_data['Abnormal Return'].mean():.2f}%")
            print(f"  Median Abnormal Return: {role_data['Abnormal Return'].median():.2f}%")
            print(f"  Mean Beta: {role_data['Beta'].mean():.3f}")
            print(f"  Mean Actual Return: {role_data['Actual Return (post-failure)'].mean():.2f}%")
        
        # Show top 5 worst and best performers
        print(f"\n🔥 Top 5 Worst Abnormal Returns:")
        worst_performers = df.nsmallest(5, 'Abnormal Return')[['Stock Ticker', 'Company', 'Role', 'Market Benchmark', 'Abnormal Return']]
        for _, row in worst_performers.iterrows():
            print(f"  {row['Stock Ticker']} ({row['Company']}) - {row['Role']} vs {row['Market Benchmark']}: {row['Abnormal Return']:.1f}%")
        
        print(f"\n⭐ Top 5 Best Abnormal Returns:")
        best_performers = df.nlargest(5, 'Abnormal Return')[['Stock Ticker', 'Company', 'Role', 'Market Benchmark', 'Abnormal Return']]
        for _, row in best_performers.iterrows():
            print(f"  {row['Stock Ticker']} ({row['Company']}) - {row['Role']} vs {row['Market Benchmark']}: {row['Abnormal Return']:.1f}%")
        
        print("=" * 80)
    
    def run_comprehensive_capm_analysis(self, export_to_excel: bool = True, filename: str = "Complete_CAPM_Analysis_All_Deals.xlsx"):
        """
        Run comprehensive CAPM analysis for ALL failed M&A deals with all time windows (TERMINATION DATES)
        
        This method calculates CAPM abnormal returns for ALL deals with time windows:
        - Short-term: 1, 3, 7 days
        - Long-term: 30, 90, 180 days (1, 3, 6 months)
        
        Parameters:
        -----------
        export_to_excel : bool
            Whether to export results to Excel file
        filename : str
            Name of the Excel file to save
            
        Returns:
        --------
        pd.DataFrame
            Comprehensive CAPM analysis results
        """
        print("🔍 Starting COMPREHENSIVE CAPM Analysis for ALL Failed M&A Deals (TERMINATION DATES)...")
        print("=" * 80)
        print(f"📊 Analyzing ALL {len(self.deals)} failed deals with CAPM model")
        print("📈 Using both S&P 500 (^GSPC) and VTI as market benchmarks")
        print("⏰ Time windows: 1, 3, 7 days AND 30, 90, 180 days (1, 3, 6 months)")
        print("🎯 Event: Deal Termination Dates")
        print("=" * 80)
        
        capm_results = []
        processed_deals = 0
        
        # Process ALL deals
        for deal in self.deals:
            processed_deals += 1
            print(f"📋 Processing deal {processed_deals}/{len(self.deals)}: {deal['acquirer']} → {deal['target']}")
            
            # Analyze both acquirer and target
            for role, ticker_key in [("Acquirer", "acq_ticker"), ("Target", "target_ticker")]:
                ticker = deal[ticker_key]
                company_name = deal[role.lower()]
                
                # Create base result row for ALL deals (including those without tickers)
                result_row = {
                    "Company": company_name,
                    "Role": role,
                    "Deal": f"{deal['acquirer']} → {deal['target']}",
                    "Announced Date": deal.get("announced_date", "N/A"),
                    "Closed Date": deal["termination_date"],
                    "Deal Value": deal["value"],
                    "Reason": deal.get("reason", "N/A"),
                    "Ticker": ticker if ticker else "Private/Unavailable"
                }
                
                if not ticker:
                    # Add entry for deals without ticker data
                    for days in self.short_windows + self.long_windows:
                        result_row[f"bounce_{days}D"] = "No ticker data"
                        result_row[f"capm_abnormal_{days}D"] = "No ticker data"
                        result_row[f"sp500_beta_{days}D"] = "No ticker data"
                        result_row[f"vti_beta_{days}D"] = "No ticker data"
                    
                    result_row["beta"] = "No ticker data"
                    result_row["vti_beta"] = "No ticker data"
                    result_row["expected_return"] = "No ticker data"
                    result_row["alpha"] = "No ticker data"
                    
                    capm_results.append(result_row)
                    continue
                
                try:
                    # Get failure date
                    failure_date = deal["termination_date"]
                    failure_dt = datetime.strptime(failure_date, "%Y-%m-%d")
                    
                    # Download stock data
                    stock_data = yf.download(
                        ticker,
                        start=(failure_dt - timedelta(days=300)).strftime("%Y-%m-%d"),
                        end=(failure_dt + timedelta(days=300)).strftime("%Y-%m-%d"),
                        progress=False
                    )
                    
                    if stock_data.empty:
                        continue
                    
                    # Download market data (S&P 500 and VTI)
                    sp500_data = yf.download(
                        "^GSPC",
                        start=(failure_dt - timedelta(days=300)).strftime("%Y-%m-%d"),
                        end=(failure_dt + timedelta(days=300)).strftime("%Y-%m-%d"),
                        progress=False
                    )
                    
                    vti_data = yf.download(
                        "VTI",
                        start=(failure_dt - timedelta(days=300)).strftime("%Y-%m-%d"),
                        end=(failure_dt + timedelta(days=300)).strftime("%Y-%m-%d"),
                        progress=False
                    )
                    
                    if sp500_data.empty or vti_data.empty:
                        continue
                    
                    # Calculate CAPM parameters for both market benchmarks
                    # S&P 500 Analysis
                    stock_returns = stock_data['Close'].pct_change().dropna()
                    sp500_returns = sp500_data['Close'].pct_change().dropna()
                    
                    # Align data
                    common_dates = stock_returns.index.intersection(sp500_returns.index)
                    if len(common_dates) < 30:  # Need at least 30 days of data
                        continue
                    
                    stock_returns_aligned = stock_returns.loc[common_dates]
                    sp500_returns_aligned = sp500_returns.loc[common_dates]
                    
                    # Calculate S&P 500 beta
                    sp500_beta = np.cov(stock_returns_aligned, sp500_returns_aligned)[0,1] / np.var(sp500_returns_aligned)
                    sp500_alpha = np.mean(stock_returns_aligned) - sp500_beta * np.mean(sp500_returns_aligned)
                    
                    # VTI Analysis
                    vti_returns = vti_data['Close'].pct_change().dropna()
                    common_dates_vti = stock_returns.index.intersection(vti_returns.index)
                    if len(common_dates_vti) < 30:
                        continue
                    
                    vti_returns_aligned = vti_returns.loc[common_dates_vti]
                    stock_returns_vti_aligned = stock_returns.loc[common_dates_vti]
                    
                    # Calculate VTI beta
                    vti_beta = np.cov(stock_returns_vti_aligned, vti_returns_aligned)[0,1] / np.var(vti_returns_aligned)
                    vti_alpha = np.mean(stock_returns_vti_aligned) - vti_beta * np.mean(vti_returns_aligned)
                    
                    # Calculate returns for all time windows
                    base_price = stock_data.loc[:failure_dt].iloc[-1]["Close"]
                    
                    # Initialize result row
                    result_row = {
                        "Company": company_name,
                        "Role": role,
                        "Deal": f"{deal['acquirer']} → {deal['target']}",
                        "Announced Date": deal.get("announced_date", "N/A"),
                        "Closed Date": failure_date,
                        "Deal Value": deal["value"],
                        "Reason": deal.get("reason", "N/A"),
                        "Ticker": ticker
                    }
                    
                    # Calculate CAPM abnormal returns for all time windows
                    all_windows = self.short_windows + self.long_windows
                    
                    for days in all_windows:
                        # Calculate actual return
                        after_date = failure_dt + timedelta(days=days)
                        after_data = stock_data.loc[stock_data.index >= after_date]
                        
                        if after_data.empty:
                            result_row[f"bounce_{days}D"] = "No data"
                            result_row[f"capm_abnormal_{days}D"] = "No data"
                            result_row[f"sp500_beta_{days}D"] = "No data"
                            result_row[f"vti_beta_{days}D"] = "No data"
                        else:
                            after_price = after_data.iloc[0]["Close"]
                            actual_return = (after_price - base_price) / base_price
                            
                            # Calculate market returns for the same period
                            sp500_before = sp500_data.loc[:failure_dt].iloc[-1]["Close"]
                            sp500_after_data = sp500_data.loc[sp500_data.index >= after_date]
                            if not sp500_after_data.empty:
                                sp500_after = sp500_after_data.iloc[0]["Close"]
                                sp500_return = (sp500_after - sp500_before) / sp500_before
                                
                                # CAPM expected return (using S&P 500)
                                risk_free_rate = 0.02  # 2% annual rate
                                expected_return = risk_free_rate + sp500_beta * (sp500_return - risk_free_rate)
                                abnormal_return = actual_return - expected_return
                                
                                result_row[f"bounce_{days}D"] = round(actual_return * 100, 2)
                                result_row[f"capm_abnormal_{days}D"] = round(abnormal_return * 100, 2)
                                result_row[f"sp500_beta_{days}D"] = round(sp500_beta, 4)
                                result_row[f"vti_beta_{days}D"] = round(vti_beta, 4)
                            else:
                                result_row[f"bounce_{days}D"] = round(actual_return * 100, 2)
                                result_row[f"capm_abnormal_{days}D"] = "No market data"
                                result_row[f"sp500_beta_{days}D"] = round(sp500_beta, 4)
                                result_row[f"vti_beta_{days}D"] = round(vti_beta, 4)
                    
                    # Add overall CAPM metrics
                    result_row["beta"] = round(sp500_beta, 4)
                    result_row["vti_beta"] = round(vti_beta, 4)
                    result_row["expected_return"] = round((risk_free_rate + sp500_beta * 0.08) * 100, 4)  # Assuming 8% market return
                    result_row["alpha"] = round(sp500_alpha * 100, 4)
                    
                    capm_results.append(result_row)
                    
                except Exception as e:
                    print(f"⚠️ Error processing {ticker}: {str(e)}")
                    continue
        
        # Create DataFrame
        df = pd.DataFrame(capm_results)
        
        if df.empty:
            print("❌ No valid data found for CAPM analysis")
            return None
        
        # Print summary statistics
        print("\n" + "=" * 80)
        print("📊 COMPREHENSIVE CAPM ANALYSIS SUMMARY")
        print("=" * 80)
        print(f"✅ Successfully analyzed {len(df)} company observations")
        print(f"📈 Total deals processed: {processed_deals}")
        print(f"🏢 Unique companies: {df['Company'].nunique()}")
        print(f"🎯 Acquirers: {len(df[df['Role'] == 'Acquirer'])}")
        print(f"🎯 Targets: {len(df[df['Role'] == 'Target'])}")
        
        # Time window summary
        print(f"\n⏰ Time Windows Analyzed:")
        for days in self.short_windows:
            valid_data = df[f"bounce_{days}D"].apply(lambda x: isinstance(x, (int, float)))
            print(f"   {days} days: {valid_data.sum()} observations")
        
        for days in self.long_windows:
            valid_data = df[f"bounce_{days}D"].apply(lambda x: isinstance(x, (int, float)))
            print(f"   {days} days ({days//30} months): {valid_data.sum()} observations")
        
        # Export to Excel
        if export_to_excel:
            try:
                with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                    # Main analysis sheet
                    df.to_excel(writer, sheet_name='CAPM Analysis', index=False)
                    
                    # Summary statistics sheet
                    summary_data = []
                    for days in self.short_windows + self.long_windows:
                        valid_data = df[f"bounce_{days}D"].apply(lambda x: isinstance(x, (int, float)))
                        if valid_data.sum() > 0:
                            returns = df.loc[valid_data, f"bounce_{days}D"]
                            abnormal_returns = df.loc[valid_data, f"capm_abnormal_{days}D"]
                            abnormal_returns = abnormal_returns.apply(lambda x: x if isinstance(x, (int, float)) else np.nan)
                            
                            summary_data.append({
                                "Time Window": f"{days} days",
                                "Observations": len(returns),
                                "Mean Return (%)": round(returns.mean(), 2),
                                "Median Return (%)": round(returns.median(), 2),
                                "Std Dev (%)": round(returns.std(), 2),
                                "Mean Abnormal Return (%)": round(abnormal_returns.mean(), 2),
                                "Median Abnormal Return (%)": round(abnormal_returns.median(), 2)
                            })
                    
                    summary_df = pd.DataFrame(summary_data)
                    summary_df.to_excel(writer, sheet_name='Summary Statistics', index=False)
                
                print(f"\n✅ Excel file saved: {filename}")
                print(f"📊 Main sheet: CAPM Analysis ({len(df)} rows)")
                print(f"📈 Summary sheet: Summary Statistics ({len(summary_df)} time windows)")
                
            except Exception as e:
                print(f"❌ Error saving Excel file: {str(e)}")
        
        return df
    
    def run_announcement_capm_analysis(self, export_to_excel: bool = True, filename: str = "Complete_CAPM_Analysis_Announcement_Dates.xlsx"):
        """
        Run comprehensive CAPM analysis for ALL failed M&A deals with all time windows (ANNOUNCEMENT DATES)
        
        This method calculates CAPM abnormal returns for ALL deals with time windows:
        - Short-term: 1, 3, 7 days
        - Long-term: 30, 90, 180 days (1, 3, 6 months)
        
        Parameters:
        -----------
        export_to_excel : bool
            Whether to export results to Excel file
        filename : str
            Name of the Excel file to save
            
        Returns:
        --------
        pd.DataFrame
            Comprehensive CAPM analysis results for announcement dates
        """
        print("🔍 Starting COMPREHENSIVE CAPM Analysis for ALL Failed M&A Deals (ANNOUNCEMENT DATES)...")
        print("=" * 80)
        print(f"📊 Analyzing ALL {len(self.deals)} failed deals with CAPM model")
        print("📈 Using both S&P 500 (^GSPC) and VTI as market benchmarks")
        print("⏰ Time windows: 1, 3, 7 days AND 30, 90, 180 days (1, 3, 6 months)")
        print("🎯 Event: Deal Announcement Dates")
        print("=" * 80)
        
        capm_results = []
        processed_deals = 0
        
        # Process ALL deals
        for deal in self.deals:
            processed_deals += 1
            print(f"📋 Processing deal {processed_deals}/{len(self.deals)}: {deal['acquirer']} → {deal['target']}")
            
            # Analyze both acquirer and target
            for role, ticker_key in [("Acquirer", "acq_ticker"), ("Target", "target_ticker")]:
                ticker = deal[ticker_key]
                company_name = deal[role.lower()]
                
                # Create base result row for ALL deals (including those without tickers)
                result_row = {
                    "Company": company_name,
                    "Role": role,
                    "Deal": f"{deal['acquirer']} → {deal['target']}",
                    "Announced Date": deal.get("announced_date", "N/A"),
                    "Closed Date": deal["termination_date"],
                    "Deal Value": deal["value"],
                    "Reason": deal.get("reason", "N/A"),
                    "Ticker": ticker if ticker else "Private/Unavailable"
                }
                
                if not ticker:
                    # Add entry for deals without ticker data
                    for days in self.short_windows + self.long_windows:
                        result_row[f"bounce_{days}D"] = "No ticker data"
                        result_row[f"capm_abnormal_{days}D"] = "No ticker data"
                        result_row[f"sp500_beta_{days}D"] = "No ticker data"
                        result_row[f"vti_beta_{days}D"] = "No ticker data"
                    
                    result_row["beta"] = "No ticker data"
                    result_row["vti_beta"] = "No ticker data"
                    result_row["expected_return"] = "No ticker data"
                    result_row["alpha"] = "No ticker data"
                    
                    capm_results.append(result_row)
                    continue
                
                # Check if announcement date exists
                if not deal.get("announced_date"):
                    # Add entry for deals without announcement date
                    for days in self.short_windows + self.long_windows:
                        result_row[f"bounce_{days}D"] = "No announcement date"
                        result_row[f"capm_abnormal_{days}D"] = "No announcement date"
                        result_row[f"sp500_beta_{days}D"] = "No announcement date"
                        result_row[f"vti_beta_{days}D"] = "No announcement date"
                    
                    result_row["beta"] = "No announcement date"
                    result_row["vti_beta"] = "No announcement date"
                    result_row["expected_return"] = "No announcement date"
                    result_row["alpha"] = "No announcement date"
                    
                    capm_results.append(result_row)
                    continue
                
                try:
                    # Get announcement date
                    announcement_date = deal["announced_date"]
                    announcement_dt = datetime.strptime(announcement_date, "%Y-%m-%d")
                    
                    # Download stock data
                    stock_data = yf.download(
                        ticker,
                        start=(announcement_dt - timedelta(days=300)).strftime("%Y-%m-%d"),
                        end=(announcement_dt + timedelta(days=300)).strftime("%Y-%m-%d"),
                        progress=False
                    )
                    
                    if stock_data.empty:
                        continue
                    
                    # Download market data (S&P 500 and VTI)
                    sp500_data = yf.download(
                        "^GSPC",
                        start=(announcement_dt - timedelta(days=300)).strftime("%Y-%m-%d"),
                        end=(announcement_dt + timedelta(days=300)).strftime("%Y-%m-%d"),
                        progress=False
                    )
                    
                    vti_data = yf.download(
                        "VTI",
                        start=(announcement_dt - timedelta(days=300)).strftime("%Y-%m-%d"),
                        end=(announcement_dt + timedelta(days=300)).strftime("%Y-%m-%d"),
                        progress=False
                    )
                    
                    if sp500_data.empty or vti_data.empty:
                        continue
                    
                    # Calculate CAPM parameters for both market benchmarks
                    # S&P 500 Analysis
                    stock_returns = stock_data['Close'].pct_change().dropna()
                    sp500_returns = sp500_data['Close'].pct_change().dropna()
                    
                    # Align data
                    common_dates = stock_returns.index.intersection(sp500_returns.index)
                    if len(common_dates) < 30:  # Need at least 30 days of data
                        continue
                    
                    stock_returns_aligned = stock_returns.loc[common_dates]
                    sp500_returns_aligned = sp500_returns.loc[common_dates]
                    
                    # Calculate S&P 500 beta
                    sp500_beta = np.cov(stock_returns_aligned, sp500_returns_aligned)[0,1] / np.var(sp500_returns_aligned)
                    sp500_alpha = np.mean(stock_returns_aligned) - sp500_beta * np.mean(sp500_returns_aligned)
                    
                    # VTI Analysis
                    vti_returns = vti_data['Close'].pct_change().dropna()
                    common_dates_vti = stock_returns.index.intersection(vti_returns.index)
                    if len(common_dates_vti) < 30:
                        continue
                    
                    stock_returns_vti_aligned = stock_returns.loc[common_dates_vti]
                    vti_returns_aligned = vti_returns.loc[common_dates_vti]
                    
                    # Calculate VTI beta
                    vti_beta = np.cov(stock_returns_vti_aligned, vti_returns_aligned)[0,1] / np.var(vti_returns_aligned)
                    vti_alpha = np.mean(stock_returns_vti_aligned) - vti_beta * np.mean(vti_returns_aligned)
                    
                    # Calculate abnormal returns for each time window
                    all_windows = self.short_windows + self.long_windows
                    
                    for days in all_windows:
                        try:
                            # Get stock price before and after announcement
                            before_data = stock_data[stock_data.index < announcement_dt]
                            after_data = stock_data[stock_data.index >= announcement_dt]
                            
                            if not before_data.empty and not after_data.empty:
                                # Get prices at specific intervals
                                before_price = before_data.iloc[-1]['Close']
                                
                                # Get price after specified days
                                if len(after_data) >= days:
                                    after_price = after_data.iloc[days-1]['Close']
                                else:
                                    after_price = after_data.iloc[-1]['Close']
                                
                                # Calculate actual return
                                actual_return = (after_price - before_price) / before_price
                                
                                # Get market returns for the same period
                                sp500_before = sp500_data[sp500_data.index < announcement_dt]
                                sp500_after = sp500_data[sp500_data.index >= announcement_dt]
                                
                                vti_before = vti_data[vti_data.index < announcement_dt]
                                vti_after = vti_data[vti_data.index >= announcement_dt]
                                
                                if not sp500_before.empty and not sp500_after.empty and not vti_before.empty and not vti_after.empty:
                                    sp500_before_price = sp500_before.iloc[-1]['Close']
                                    vti_before_price = vti_before.iloc[-1]['Close']
                                    
                                    if len(sp500_after) >= days:
                                        sp500_after_price = sp500_after.iloc[days-1]['Close']
                                    else:
                                        sp500_after_price = sp500_after.iloc[-1]['Close']
                                    
                                    if len(vti_after) >= days:
                                        vti_after_price = vti_after.iloc[days-1]['Close']
                                    else:
                                        vti_after_price = vti_after.iloc[-1]['Close']
                                    
                                    sp500_return = (sp500_after_price - sp500_before_price) / sp500_before_price
                                    vti_return = (vti_after_price - vti_before_price) / vti_before_price
                                    
                                    # Calculate expected return using CAPM (using S&P 500 as market)
                                    risk_free_rate = 0.02  # 2% annual risk-free rate
                                    expected_return = risk_free_rate/252 * days + sp500_beta * sp500_return
                                    
                                    # Calculate abnormal return
                                    abnormal_return = actual_return - expected_return
                                    
                                    # Store results
                                    result_row[f"bounce_{days}D"] = round(actual_return * 100, 2)
                                    result_row[f"capm_abnormal_{days}D"] = round(abnormal_return * 100, 2)
                                    result_row[f"sp500_beta_{days}D"] = round(sp500_beta, 4)
                                    result_row[f"vti_beta_{days}D"] = round(vti_beta, 4)
                                else:
                                    result_row[f"bounce_{days}D"] = "No market data"
                                    result_row[f"capm_abnormal_{days}D"] = "No market data"
                                    result_row[f"sp500_beta_{days}D"] = "No market data"
                                    result_row[f"vti_beta_{days}D"] = "No market data"
                            else:
                                result_row[f"bounce_{days}D"] = "No stock data"
                                result_row[f"capm_abnormal_{days}D"] = "No stock data"
                                result_row[f"sp500_beta_{days}D"] = "No stock data"
                                result_row[f"vti_beta_{days}D"] = "No stock data"
                                
                        except Exception as e:
                            result_row[f"bounce_{days}D"] = f"Error: {str(e)}"
                            result_row[f"capm_abnormal_{days}D"] = f"Error: {str(e)}"
                            result_row[f"sp500_beta_{days}D"] = f"Error: {str(e)}"
                            result_row[f"vti_beta_{days}D"] = f"Error: {str(e)}"
                    
                    # Store overall beta and alpha
                    result_row["beta"] = round(sp500_beta, 4)
                    result_row["vti_beta"] = round(vti_beta, 4)
                    result_row["expected_return"] = round(sp500_alpha, 4)
                    result_row["alpha"] = round(sp500_alpha, 4)
                    
                    capm_results.append(result_row)
                    
                except Exception as e:
                    print(f"⚠️ Error processing {ticker}: {str(e)}")
                    # Add error entry
                    for days in self.short_windows + self.long_windows:
                        result_row[f"bounce_{days}D"] = f"Error: {str(e)}"
                        result_row[f"capm_abnormal_{days}D"] = f"Error: {str(e)}"
                        result_row[f"sp500_beta_{days}D"] = f"Error: {str(e)}"
                        result_row[f"vti_beta_{days}D"] = f"Error: {str(e)}"
                    
                    result_row["beta"] = f"Error: {str(e)}"
                    result_row["vti_beta"] = f"Error: {str(e)}"
                    result_row["expected_return"] = f"Error: {str(e)}"
                    result_row["alpha"] = f"Error: {str(e)}"
                    
                    capm_results.append(result_row)
        
        # Create DataFrame and save results
        if capm_results:
            capm_df = pd.DataFrame(capm_results)
            
            if export_to_excel:
                # Create Excel writer
                with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                    # Main CAPM analysis sheet
                    capm_df.to_excel(writer, sheet_name='CAPM Analysis', index=False)
                    
                    # Summary statistics sheet
                    summary_data = []
                    
                    # Calculate summary statistics for each time window
                    for days in all_windows:
                        bounce_col = f"bounce_{days}D"
                        abnormal_col = f"capm_abnormal_{days}D"
                        
                        # Filter numeric values
                        bounce_values = pd.to_numeric(capm_df[bounce_col], errors='coerce').dropna()
                        abnormal_values = pd.to_numeric(capm_df[abnormal_col], errors='coerce').dropna()
                        
                        if len(bounce_values) > 0:
                            summary_data.append({
                                "Time Window": f"{days} days",
                                "Observations": len(bounce_values),
                                "Mean Bounce (%)": round(bounce_values.mean(), 2),
                                "Median Bounce (%)": round(bounce_values.median(), 2),
                                "Std Dev Bounce (%)": round(bounce_values.std(), 2),
                                "Min Bounce (%)": round(bounce_values.min(), 2),
                                "Max Bounce (%)": round(bounce_values.max(), 2)
                            })
                        
                        if len(abnormal_values) > 0:
                            summary_data.append({
                                "Time Window": f"{days} days (Abnormal)",
                                "Observations": len(abnormal_values),
                                "Mean Abnormal Return (%)": round(abnormal_values.mean(), 2),
                                "Median Abnormal Return (%)": round(abnormal_values.median(), 2),
                                "Std Dev Abnormal Return (%)": round(abnormal_values.std(), 2),
                                "Min Abnormal Return (%)": round(abnormal_values.min(), 2),
                                "Max Abnormal Return (%)": round(abnormal_values.max(), 2)
                            })
                    
                    summary_df = pd.DataFrame(summary_data)
                    summary_df.to_excel(writer, sheet_name='Summary Statistics', index=False)
                
                print(f"\n✅ Excel file saved: {filename}")
                print(f"📊 Main sheet: CAPM Analysis ({len(capm_df)} rows)")
                print(f"📈 Summary sheet: Summary Statistics ({len(summary_df)} time windows)")
            
            # Print summary
            print("\n" + "=" * 80)
            print("📊 COMPREHENSIVE CAPM ANALYSIS SUMMARY (ANNOUNCEMENT DATES)")
            print("=" * 80)
            print(f"✅ Successfully analyzed {len(capm_df)} company observations")
            print(f"📈 Total deals processed: {len(self.deals)}")
            print(f"🏢 Unique companies: {capm_df['Company'].nunique()}")
            print(f"🎯 Acquirers: {len(capm_df[capm_df['Role'] == 'Acquirer'])}")
            print(f"🎯 Targets: {len(capm_df[capm_df['Role'] == 'Target'])}")
            
            # Count observations by time window
            print(f"\n⏰ Time Windows Analyzed:")
            for days in all_windows:
                bounce_col = f"bounce_{days}D"
                valid_obs = len(pd.to_numeric(capm_df[bounce_col], errors='coerce').dropna())
                print(f"   {days} days: {valid_obs} observations")
            
            return capm_df
        else:
            print("❌ No results to save")
            return None


# Example usage and testing
if __name__ == "__main__":
    # Create analyzer instance
    analyzer = FailedMAAnalyzer()
    
    # Run the analysis
    print("🚀 Starting Comprehensive Failed M&A Analysis...")
    print(f"📊 Analyzing {len(analyzer.deals)} failed deals...")
    
    # Run analysis and export to Excel
    df = analyzer.run_analysis(export_to_excel=True, filename="Comprehensive_Failed_MA_Stock_Impact_Report.xlsx")
    
    print("\n✅ Analysis complete!")
    print(f"📈 Total observations: {len(df)}")
    print(f"🏢 Unique companies: {df['Company'].nunique()}")
    print(f"📋 Roles analyzed: {df['Role'].value_counts().to_dict()}")
    
    # Show sample results
    print("\n📊 Sample Results:")
    print(df.head(10).to_string())
if __name__ == "__main__":
    # Initialize CAPM calculator
    capm = CAPM(risk_free_rate=0.02)
    
    print("=" * 60)
    print("FAILED M&A DEALS CAPM ANALYSIS")
    print("=" * 60)
    
    # Initialize M&A analyzer
    ma_analyzer = FailedMAAnalyzer()
    
    # Get all deals with valid tickers
    valid_deals = []
    for deal in ma_analyzer.deals:
        if deal["acq_ticker"] or deal["target_ticker"]:
            valid_deals.append(deal)
    
    print(f"Found {len(valid_deals)} deals with valid tickers out of {len(ma_analyzer.deals)} total deals")
    
    # Analyze each deal's CAPM metrics
    deal_capm_results = []
    
    for i, deal in enumerate(valid_deals, 1):
        print(f"\nAnalyzing deal {i}/{len(valid_deals)}: {deal['acquirer']} → {deal['target']}")
        
        # Analyze acquirer if ticker available
        if deal["acq_ticker"]:
            try:
                # Use S&P 500 as market benchmark (VII seems to be delisted)
                beta_results = capm.calculate_multi_market_beta(deal["acq_ticker"], ["^GSPC"], 
                                                              start_date="2020-01-01", 
                                                              interval="1wk")
                
                if "^GSPC" in beta_results and "error" not in beta_results["^GSPC"]:
                    result = beta_results["^GSPC"]
                    deal_capm_results.append({
                        "Company": deal["acquirer"],
                        "Role": "Acquirer",
                        "Ticker": deal["acq_ticker"],
                        "Deal": f"{deal['acquirer']} → {deal['target']}",
                        "Deal_Value": deal["value"],
                        "Termination_Date": deal["termination_date"],
                        "Beta": result["beta"],
                        "Alpha": result["alpha"],
                        "R_squared": result["r_squared"],
                        "Data_Points": result["data_points"]
                    })
                    print(f"  ✓ {deal['acquirer']} ({deal['acq_ticker']}): Beta = {result['beta']:.3f}, R² = {result['r_squared']:.3f}")
                else:
                    print(f"  ✗ {deal['acquirer']} ({deal['acq_ticker']}): No data available")
            except Exception as e:
                print(f"  ✗ {deal['acquirer']} ({deal['acq_ticker']}): Error - {str(e)}")
        
        # Analyze target if ticker available
        if deal["target_ticker"]:
            try:
                beta_results = capm.calculate_multi_market_beta(deal["target_ticker"], ["^GSPC"], 
                                                              start_date="2020-01-01", 
                                                              interval="1wk")
                
                if "^GSPC" in beta_results and "error" not in beta_results["^GSPC"]:
                    result = beta_results["^GSPC"]
                    deal_capm_results.append({
                        "Company": deal["target"],
                        "Role": "Target",
                        "Ticker": deal["target_ticker"],
                        "Deal": f"{deal['acquirer']} → {deal['target']}",
                        "Deal_Value": deal["value"],
                        "Termination_Date": deal["termination_date"],
                        "Beta": result["beta"],
                        "Alpha": result["alpha"],
                        "R_squared": result["r_squared"],
                        "Data_Points": result["data_points"]
                    })
                    print(f"  ✓ {deal['target']} ({deal['target_ticker']}): Beta = {result['beta']:.3f}, R² = {result['r_squared']:.3f}")
                else:
                    print(f"  ✗ {deal['target']} ({deal['target_ticker']}): No data available")
            except Exception as e:
                print(f"  ✗ {deal['target']} ({deal['target_ticker']}): Error - {str(e)}")
    
    # Create DataFrame and save results
    if deal_capm_results:
        capm_df = pd.DataFrame(deal_capm_results)
        capm_df.to_excel("Failed_MA_CAPM_Analysis.xlsx", index=False)
        print(f"\n✅ CAPM analysis complete. Results saved to: Failed_MA_CAPM_Analysis.xlsx")
        
        # Print summary statistics
        print("\n" + "=" * 60)
        print("CAPM ANALYSIS SUMMARY STATISTICS")
        print("=" * 60)
        
        print(f"\nTotal companies analyzed: {len(capm_df)}")
        print(f"Acquirers: {len(capm_df[capm_df['Role'] == 'Acquirer'])}")
        print(f"Targets: {len(capm_df[capm_df['Role'] == 'Target'])}")
        
        print(f"\nBeta Statistics:")
        print(f"  Mean Beta: {capm_df['Beta'].mean():.3f}")
        print(f"  Median Beta: {capm_df['Beta'].median():.3f}")
        print(f"  Min Beta: {capm_df['Beta'].min():.3f}")
        print(f"  Max Beta: {capm_df['Beta'].max():.3f}")
        
        print(f"\nR-squared Statistics:")
        print(f"  Mean R²: {capm_df['R_squared'].mean():.3f}")
        print(f"  Median R²: {capm_df['R_squared'].median():.3f}")
        
        # Show top 5 highest and lowest beta companies
        print(f"\nTop 5 Highest Beta Companies:")
        top_beta = capm_df.nlargest(5, 'Beta')[['Company', 'Ticker', 'Role', 'Beta']]
        for _, row in top_beta.iterrows():
            print(f"  {row['Company']} ({row['Ticker']}) - {row['Role']}: {row['Beta']:.3f}")
        
        print(f"\nTop 5 Lowest Beta Companies:")
        low_beta = capm_df.nsmallest(5, 'Beta')[['Company', 'Ticker', 'Role', 'Beta']]
        for _, row in low_beta.iterrows():
            print(f"  {row['Company']} ({row['Ticker']}) - {row['Role']}: {row['Beta']:.3f}")
    
    # Calculate abnormal returns for each company around deal failure
    print("\n" + "=" * 60)
    print("ABNORMAL RETURNS ANALYSIS FOR FAILED ACQUISITIONS")
    print("=" * 60)
    
    abnormal_returns_data = []
    
    for deal in valid_deals:
        # Process acquirer
        if deal["acq_ticker"]:
            try:
                ticker = deal["acq_ticker"]
                failure_date = deal["termination_date"]
                
                # Get beta from previous analysis
                beta_results = capm.calculate_multi_market_beta(ticker, ["^GSPC", "VTI"], 
                                                              start_date="2020-01-01", 
                                                              interval="1wk")
                
                if "^GSPC" in beta_results and "error" not in beta_results["^GSPC"]:
                    beta = beta_results["^GSPC"]["beta"]
                    
                    # Calculate expected return using CAPM (assuming 10% market return)
                    expected_return = 0.02 + beta * (0.10 - 0.02)  # Risk-free rate = 2%
                    
                    # Calculate actual returns around failure date
                    failure_dt = datetime.strptime(failure_date, "%Y-%m-%d")
                    
                    # Get stock data around failure date
                    stock_data = yf.download(ticker, 
                                           start=(failure_dt - timedelta(days=30)).strftime("%Y-%m-%d"),
                                           end=(failure_dt + timedelta(days=30)).strftime("%Y-%m-%d"), 
                                           progress=False)
                    
                    # Get market data
                    sp500_data = yf.download("^GSPC", 
                                           start=(failure_dt - timedelta(days=30)).strftime("%Y-%m-%d"),
                                           end=(failure_dt + timedelta(days=30)).strftime("%Y-%m-%d"), 
                                           progress=False)
                    
                    vti_data = yf.download("VTI", 
                                         start=(failure_dt - timedelta(days=30)).strftime("%Y-%m-%d"),
                                         end=(failure_dt + timedelta(days=30)).strftime("%Y-%m-%d"), 
                                         progress=False)
                    
                    if not stock_data.empty and not sp500_data.empty and not vti_data.empty:
                        # Calculate returns
                        stock_before = stock_data.loc[:failure_dt].iloc[-1]["Close"]
                        stock_after = stock_data.loc[stock_data.index > failure_dt].iloc[0]["Close"]
                        actual_return = ((stock_after - stock_before) / stock_before) * 100
                        
                        sp500_before = sp500_data.loc[:failure_dt].iloc[-1]["Close"]
                        sp500_after = sp500_data.loc[sp500_data.index > failure_dt].iloc[0]["Close"]
                        sp500_return = ((sp500_after - sp500_before) / sp500_before) * 100
                        
                        vti_before = vti_data.loc[:failure_dt].iloc[-1]["Close"]
                        vti_after = vti_data.loc[vti_data.index > failure_dt].iloc[0]["Close"]
                        vti_return = ((vti_after - vti_before) / vti_before) * 100
                        
                        # Calculate abnormal return
                        abnormal_return = actual_return - expected_return
                        
                        # Store data
                        abnormal_returns_data.append({
                            "Stock Ticker": ticker,
                            "Company": deal["acquirer"],
                            "Role": "Acquirer",
                            "Deal": f"{deal['acquirer']} → {deal['target']}",
                            "Failure Date": failure_date,
                            "Deal Value": deal["value"],
                            "Beta": beta,
                            "Expected Return (CAPM)": expected_return * 100,
                            "Actual Return (post-failure)": actual_return,
                            "Abnormal Return": abnormal_return,
                            "Market Return (S&P)": sp500_return,
                            "Market Return (VTI)": vti_return
                        })
                        
                        print(f"\n{ticker} ({deal['acquirer']} - Acquirer):")
                        print(f"  Failure date: {failure_date}")
                        print(f"  Beta: {beta:.2f}")
                        print(f"  Expected return (CAPM): {expected_return*100:+.1f}%")
                        print(f"  Actual return (post-failure): {actual_return:+.1f}%")
                        print(f"  Abnormal return: {abnormal_return:+.1f}%")
                        print(f"  Market return (S&P): {sp500_return:+.1f}%")
                        print(f"  Market return (VTI): {vti_return:+.1f}%")
                    
            except Exception as e:
                print(f"Error processing {deal['acq_ticker']}: {str(e)}")
        
        # Process target
        if deal["target_ticker"]:
            try:
                ticker = deal["target_ticker"]
                failure_date = deal["termination_date"]
                
                # Get beta from previous analysis
                beta_results = capm.calculate_multi_market_beta(ticker, ["^GSPC", "VTI"], 
                                                              start_date="2020-01-01", 
                                                              interval="1wk")
                
                if "^GSPC" in beta_results and "error" not in beta_results["^GSPC"]:
                    beta = beta_results["^GSPC"]["beta"]
                    
                    # Calculate expected return using CAPM (assuming 10% market return)
                    expected_return = 0.02 + beta * (0.10 - 0.02)  # Risk-free rate = 2%
                    
                    # Calculate actual returns around failure date
                    failure_dt = datetime.strptime(failure_date, "%Y-%m-%d")
                    
                    # Get stock data around failure date
                    stock_data = yf.download(ticker, 
                                           start=(failure_dt - timedelta(days=30)).strftime("%Y-%m-%d"),
                                           end=(failure_dt + timedelta(days=30)).strftime("%Y-%m-%d"), 
                                           progress=False)
                    
                    # Get market data
                    sp500_data = yf.download("^GSPC", 
                                           start=(failure_dt - timedelta(days=30)).strftime("%Y-%m-%d"),
                                           end=(failure_dt + timedelta(days=30)).strftime("%Y-%m-%d"), 
                                           progress=False)
                    
                    vti_data = yf.download("VTI", 
                                         start=(failure_dt - timedelta(days=30)).strftime("%Y-%m-%d"),
                                         end=(failure_dt + timedelta(days=30)).strftime("%Y-%m-%d"), 
                                         progress=False)
                    
                    if not stock_data.empty and not sp500_data.empty and not vti_data.empty:
                        # Calculate returns
                        stock_before = stock_data.loc[:failure_dt].iloc[-1]["Close"]
                        stock_after = stock_data.loc[stock_data.index > failure_dt].iloc[0]["Close"]
                        actual_return = ((stock_after - stock_before) / stock_before) * 100
                        
                        sp500_before = sp500_data.loc[:failure_dt].iloc[-1]["Close"]
                        sp500_after = sp500_data.loc[sp500_data.index > failure_dt].iloc[0]["Close"]
                        sp500_return = ((sp500_after - sp500_before) / sp500_before) * 100
                        
                        vti_before = vti_data.loc[:failure_dt].iloc[-1]["Close"]
                        vti_after = vti_data.loc[vti_data.index > failure_dt].iloc[0]["Close"]
                        vti_return = ((vti_after - vti_before) / vti_before) * 100
                        
                        # Calculate abnormal return
                        abnormal_return = actual_return - expected_return
                        
                        # Store data
                        abnormal_returns_data.append({
                            "Stock Ticker": ticker,
                            "Company": deal["target"],
                            "Role": "Target",
                            "Deal": f"{deal['acquirer']} → {deal['target']}",
                            "Failure Date": failure_date,
                            "Deal Value": deal["value"],
                            "Beta": beta,
                            "Expected Return (CAPM)": expected_return * 100,
                            "Actual Return (post-failure)": actual_return,
                            "Abnormal Return": abnormal_return,
                            "Market Return (S&P)": sp500_return,
                            "Market Return (VTI)": vti_return
                        })
                        
                        print(f"\n{ticker} ({deal['target']} - Target):")
                        print(f"  Failure date: {failure_date}")
                        print(f"  Beta: {beta:.2f}")
                        print(f"  Expected return (CAPM): {expected_return*100:+.1f}%")
                        print(f"  Actual return (post-failure): {actual_return:+.1f}%")
                        print(f"  Abnormal return: {abnormal_return:+.1f}%")
                        print(f"  Market return (S&P): {sp500_return:+.1f}%")
                        print(f"  Market return (VTI): {vti_return:+.1f}%")
                    
            except Exception as e:
                print(f"Error processing {deal['target_ticker']}: {str(e)}")
    
    # Save abnormal returns to Excel
    if abnormal_returns_data:
        abnormal_df = pd.DataFrame(abnormal_returns_data)
        abnormal_df.to_excel("Failed_MA_Abnormal_Returns.xlsx", index=False)
        print(f"\n✅ Abnormal returns analysis saved to: Failed_MA_Abnormal_Returns.xlsx")
        
        # Print summary statistics
        print("\n" + "=" * 60)
        print("ABNORMAL RETURNS SUMMARY STATISTICS")
        print("=" * 60)
        
        print(f"\nTotal companies analyzed: {len(abnormal_df)}")
        print(f"Acquirers: {len(abnormal_df[abnormal_df['Role'] == 'Acquirer'])}")
        print(f"Targets: {len(abnormal_df[abnormal_df['Role'] == 'Target'])}")
        
        print(f"\nAbnormal Return Statistics:")
        print(f"  Mean: {abnormal_df['Abnormal Return'].mean():.2f}%")
        print(f"  Median: {abnormal_df['Abnormal Return'].median():.2f}%")
        print(f"  Min: {abnormal_df['Abnormal Return'].min():.2f}%")
        print(f"  Max: {abnormal_df['Abnormal Return'].max():.2f}%")
        
        # Show top 5 worst and best performers
        print(f"\nTop 5 Worst Abnormal Returns:")
        worst_performers = abnormal_df.nsmallest(5, 'Abnormal Return')[['Stock Ticker', 'Company', 'Role', 'Abnormal Return']]
        for _, row in worst_performers.iterrows():
            print(f"  {row['Stock Ticker']} ({row['Company']}) - {row['Role']}: {row['Abnormal Return']:.1f}%")
        
        print(f"\nTop 5 Best Abnormal Returns:")
        best_performers = abnormal_df.nlargest(5, 'Abnormal Return')[['Stock Ticker', 'Company', 'Role', 'Abnormal Return']]
        for _, row in best_performers.iterrows():
            print(f"  {row['Stock Ticker']} ({row['Company']}) - {row['Role']}: {row['Abnormal Return']:.1f}%")
    
    # Show regression equations for all available companies
    print("\n" + "=" * 60)
    print("REGRESSION EQUATIONS FOR ALL AVAILABLE COMPANIES")
    print("=" * 60)
    
    # Get all unique tickers from the analysis
    all_tickers = []
    for deal in valid_deals:
        if deal["acq_ticker"]:
            all_tickers.append(deal["acq_ticker"])
        if deal["target_ticker"]:
            all_tickers.append(deal["target_ticker"])
    
    # Remove duplicates and sort
    unique_tickers = sorted(list(set(all_tickers)))
    
    print(f"\nAnalyzing {len(unique_tickers)} unique companies against both S&P 500 and VTI...")
    
    regression_results = []
    
    for i, ticker in enumerate(unique_tickers, 1):
        print(f"\n{i:2d}. {ticker} Regression Analysis:")
        try:
            # Calculate betas against both markets
            beta_results = capm.calculate_multi_market_beta(ticker, ["^GSPC", "VTI"], 
                                                          start_date="2020-01-01", 
                                                          interval="1wk")
            
            ticker_results = {"Ticker": ticker}
            
            for market, result in beta_results.items():
                if "error" not in result:
                    market_name = "S&P 500" if market == "^GSPC" else "VTI"
                    print(f"    {market_name} ({market}):")
                    print(f"      Regression Equation: R_{ticker} = {result['alpha']:.4f} + {result['beta']:.4f} × R_{market}")
                    print(f"      Beta: {result['beta']:.4f}")
                    print(f"      Alpha: {result['alpha']:.4f}")
                    print(f"      R-squared: {result['r_squared']:.4f}")
                    print(f"      P-value: {result['p_value']:.4f}")
                    print(f"      Data points: {result['data_points']}")
                    
                    # Store results for summary
                    ticker_results[f"{market}_beta"] = result['beta']
                    ticker_results[f"{market}_alpha"] = result['alpha']
                    ticker_results[f"{market}_r_squared"] = result['r_squared']
                    ticker_results[f"{market}_p_value"] = result['p_value']
                else:
                    print(f"    {market}: Error - {result['error']}")
                    ticker_results[f"{market}_error"] = result['error']
            
            regression_results.append(ticker_results)
            
        except Exception as e:
            print(f"    Error analyzing {ticker}: {str(e)}")
            regression_results.append({"Ticker": ticker, "Error": str(e)})
    
    # Save regression equations to Excel
    if regression_results:
        regression_df = pd.DataFrame(regression_results)
        regression_df.to_excel("Failed_MA_Regression_Equations.xlsx", index=False)
        print(f"\n✅ Regression equations saved to: Failed_MA_Regression_Equations.xlsx")
        
        # Print summary comparison
        print("\n" + "=" * 60)
        print("REGRESSION EQUATIONS SUMMARY")
        print("=" * 60)
        
        # Compare S&P 500 vs VTI betas
        sp500_betas = [r.get("^GSPC_beta") for r in regression_results if "^GSPC_beta" in r]
        vti_betas = [r.get("VTI_beta") for r in regression_results if "VTI_beta" in r]
        
        if sp500_betas and vti_betas:
            print(f"\nS&P 500 Beta Statistics:")
            print(f"  Mean: {np.mean(sp500_betas):.4f}")
            print(f"  Median: {np.median(sp500_betas):.4f}")
            print(f"  Min: {min(sp500_betas):.4f}")
            print(f"  Max: {max(sp500_betas):.4f}")
            
            print(f"\nVTI Beta Statistics:")
            print(f"  Mean: {np.mean(vti_betas):.4f}")
            print(f"  Median: {np.median(vti_betas):.4f}")
            print(f"  Min: {min(vti_betas):.4f}")
            print(f"  Max: {max(vti_betas):.4f}")
            
            # Show companies with biggest differences
            differences = []
            for r in regression_results:
                if "^GSPC_beta" in r and "VTI_beta" in r:
                    diff = abs(r["^GSPC_beta"] - r["VTI_beta"])
                    differences.append((r["Ticker"], diff, r["^GSPC_beta"], r["VTI_beta"]))
            
            if differences:
                differences.sort(key=lambda x: x[1], reverse=True)
                print(f"\nTop 5 Companies with Biggest Beta Differences (S&P 500 vs VTI):")
                for ticker, diff, sp500_beta, vti_beta in differences[:5]:
                    print(f"  {ticker}: S&P 500 Beta = {sp500_beta:.4f}, VTI Beta = {vti_beta:.4f}, Difference = {diff:.4f}")
    
    # Run the original failed M&A stock impact analysis
    print("\n" + "=" * 60)
    print("FAILED M&A STOCK IMPACT ANALYSIS")
    print("=" * 60)
    ma_analyzer.run_analysis() 