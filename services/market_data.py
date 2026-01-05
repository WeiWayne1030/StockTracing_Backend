import yfinance as yf
import asyncio
import logging
import os
import certifi
import requests
import urllib3
import pandas as pd

# Disable insecure request warnings if we need to use verify=False
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Fix for curl_cffi (used by yfinance) SSL certificate issues in some environments
os.environ["CURL_CA_BUNDLE"] = certifi.where()

logger = logging.getLogger(__name__)


async def get_stock_history(symbol: str, period: str = "1mo", interval: str = "1d"):
    loop = asyncio.get_running_loop()

    def fetch():
        # Try yfinance first
        try:
            df = yf.download(
                symbol,
                period=period,
                interval=interval,
                progress=False,
                threads=False
            )

            if df is not None and not df.empty:
                df = df.reset_index()
                time_col = "Datetime" if "Datetime" in df.columns else "Date"
                return [
                    {
                        "time": row[time_col].isoformat(),
                        "open": float(row["Open"]),
                        "high": float(row["High"]),
                        "low": float(row["Low"]),
                        "close": float(row["Close"]),
                        "volume": int(row["Volume"]),
                    }
                    for _, row in df.iterrows()
                ]
        except Exception as e:
            logger.warning(f"yfinance history failed for {symbol}: {e}")

        # Fallback to direct request for history
        for verify_ssl in [True, False]:
            try:
                # Yahoo Finance v8 chart API also provides history
                url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval={interval}&range={period}"
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                }
                response = requests.get(url, headers=headers, timeout=10, verify=verify_ssl)
                data = response.json()
                
                chart_data = data.get('chart', {}).get('result', [])[0]
                timestamps = chart_data.get('timestamp', [])
                indicators = chart_data.get('indicators', {}).get('quote', [])[0]
                
                history = []
                for i in range(len(timestamps)):
                    # some data might be None
                    if indicators.get('open')[i] is None: continue
                    
                    history.append({
                        "time": pd.Timestamp(timestamps[i], unit='s').isoformat(),
                        "open": float(indicators.get('open')[i]),
                        "high": float(indicators.get('high')[i]),
                        "low": float(indicators.get('low')[i]),
                        "close": float(indicators.get('close')[i]),
                        "volume": int(indicators.get('volume')[i] or 0),
                    })
                
                if history:
                    return history
            except Exception as e:
                logger.warning(f"History fallback (verify={verify_ssl}) failed for {symbol}: {e}")

        return []

    return await loop.run_in_executor(None, fetch)


async def get_stock_quote(symbol: str):
    loop = asyncio.get_running_loop()

    def fetch():
        # Try yfinance first
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="2d")
            if not hist.empty:
                last_row = hist.iloc[-1]
                last_close = last_row['Close']
                prev_close = hist.iloc[-2]['Close'] if len(hist) > 1 else last_close
                change = last_close - prev_close
                change_percent = (change / prev_close) * 100 if prev_close != 0 else 0
                
                try:
                    name = ticker.info.get("longName", symbol.upper())
                except:
                    name = symbol.upper()

                return {
                    "symbol": symbol.upper(),
                    "price": float(last_close),
                    "change": float(change),
                    "changePercent": float(change_percent),
                    "name": name,
                }
        except Exception as e:
            logger.warning(f"yfinance failed for {symbol}: {e}")

        # Fallback to direct request
        for verify_ssl in [True, False]:
            try:
                url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1d&range=2d"
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                }
                response = requests.get(url, headers=headers, timeout=10, verify=verify_ssl)
                data = response.json()
                
                result = data.get('chart', {}).get('result', [])[0]
                meta = result.get('meta', {})
                price = meta.get('regularMarketPrice')
                prev_close = meta.get('previousClose', price)
                
                if price is not None:
                    change = price - (prev_close if prev_close is not None else price)
                    change_percent = (change / prev_close) * 100 if prev_close and prev_close != 0 else 0
                    
                    return {
                        "symbol": symbol.upper(),
                        "price": float(price),
                        "change": float(change),
                        "changePercent": float(change_percent),
                        "name": symbol.upper(),
                    }
            except Exception as e:
                logger.warning(f"Quote fallback (verify={verify_ssl}) failed for {symbol}: {e}")
        
        return None

    return await loop.run_in_executor(None, fetch)