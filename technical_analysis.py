import pandas as pd
import numpy as np
from ta.trend import EMAIndicator, MACD
from ta.momentum import RSIIndicator
from typing import Dict, Tuple

class TechnicalAnalyzer:
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self._calculate_indicators()

    def _calculate_indicators(self):
        """
        Расчет технических индикаторов
        """
        # EMA
        self.df['ema_20'] = EMAIndicator(close=self.df['close'], window=20).ema_indicator()
        self.df['ema_50'] = EMAIndicator(close=self.df['close'], window=50).ema_indicator()
        self.df['ema_200'] = EMAIndicator(close=self.df['close'], window=200).ema_indicator()

        # RSI
        self.df['rsi'] = RSIIndicator(close=self.df['close']).rsi()

        # MACD
        macd = MACD(close=self.df['close'])
        self.df['macd'] = macd.macd()
        self.df['macd_signal'] = macd.macd_signal()
        self.df['macd_diff'] = macd.macd_diff()

    def analyze_timeframe(self, timeframe: str) -> Dict:
        """
        Анализ для конкретного таймфрейма
        """
        # Получаем последние значения
        latest = self.df.iloc[-1]
        prev = self.df.iloc[-2]

        # Определяем сигналы
        ema_signal = "BULLISH" if latest['ema_20'] > latest['ema_50'] else "BEARISH"
        rsi_signal = "OVERBOUGHT" if latest['rsi'] > 70 else "OVERSOLD" if latest['rsi'] < 30 else "NEUTRAL"
        macd_signal = "BULLISH" if latest['macd'] > 0 else "BEARISH"

        # Определяем общий тренд
        trend = self._determine_trend(ema_signal, rsi_signal, macd_signal)

        return {
            "timeframe": timeframe,
            "trend": trend,
            "signals": {
                "ema": ema_signal,
                "rsi": rsi_signal,
                "macd": macd_signal
            },
            "values": {
                "price": latest['close'],
                "rsi": latest['rsi'],
                "ema_20": latest['ema_20'],
                "ema_50": latest['ema_50'],
                "macd": latest['macd']
            }
        }

    def _determine_trend(self, ema_signal: str, rsi_signal: str, macd_signal: str) -> str:
        """
        Определение общего тренда на основе всех сигналов
        """
        bullish_signals = 0
        bearish_signals = 0

        if ema_signal == "BULLISH":
            bullish_signals += 1
        elif ema_signal == "BEARISH":
            bearish_signals += 1

        if rsi_signal == "OVERSOLD":
            bullish_signals += 1
        elif rsi_signal == "OVERBOUGHT":
            bearish_signals += 1

        if macd_signal == "BULLISH":
            bullish_signals += 1
        elif macd_signal == "BEARISH":
            bearish_signals += 1

        if bullish_signals >= 2:
            return "BULLISH"
        elif bearish_signals >= 2:
            return "BEARISH"
        else:
            return "NEUTRAL" 