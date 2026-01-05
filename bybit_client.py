from pybit.unified_trading import HTTP
import pandas as pd
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

class BybitClient:
    def __init__(self):
        self.client = HTTP(
            testnet=False,
            api_key=os.getenv('BYBIT_API_KEY'),
            api_secret=os.getenv('BYBIT_API_SECRET')
        )

    def get_historical_data(self, symbol: str, interval: str, limit: int = 200) -> pd.DataFrame:
        """
        Получение исторических данных для указанного символа
        """
        try:
            response = self.client.get_kline(
                category="spot",
                symbol=symbol,
                interval=interval,
                limit=limit
            )
            
            if response['retCode'] == 0:
                data = response['result']['list']
                df = pd.DataFrame(data, columns=[
                    'timestamp', 'open', 'high', 'low', 'close', 'volume',
                    'turnover'
                ])
                
                # Преобразование типов данных
                df['timestamp'] = pd.to_numeric(df['timestamp'], errors='coerce')
                df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
                for col in ['open', 'high', 'low', 'close', 'volume']:
                    df[col] = df[col].astype(float)
                
                return df
            else:
                raise Exception(f"Error fetching data: {response['retMsg']}")
                
        except Exception as e:
            print(f"Error in get_historical_data: {str(e)}")
            return pd.DataFrame()

    def get_all_symbols(self) -> list:
        """
        Получение списка всех доступных торговых пар
        """
        try:
            response = self.client.get_instruments_info(
                category="spot"
            )
            
            if response['retCode'] == 0:
                symbols = [item['symbol'] for item in response['result']['list']]
                return [s for s in symbols if s.endswith('USDT')]
            else:
                raise Exception(f"Error fetching symbols: {response['retMsg']}")
                
        except Exception as e:
            print(f"Error in get_all_symbols: {str(e)}")
            return [] 