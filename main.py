import asyncio
import schedule
import time
from bybit_client import BybitClient
from technical_analysis import TechnicalAnalyzer
from telegram_bot import TelegramNotifier
from datetime import datetime, timedelta

class CryptoAnalyzer:
    def __init__(self):
        self.bybit_client = BybitClient()
        self.telegram_notifier = TelegramNotifier()
        self.timeframes = {
            'short': ['1', '5', '15', '30', '60'],  # 1m, 5m, 15m, 30m, 1h, 4h
            'medium': ['240', 'D'],  # 1d, 1w
            'long': ['W','M']  # 1M
        }

    async def analyze_symbol(self, symbol: str):
        """
        Анализ конкретного символа
        """
        analysis_results = {}
        
        for timeframe in self.timeframes['short'] + self.timeframes['medium'] + self.timeframes['long']:
            try:
                # Получаем исторические данные
                df = self.bybit_client.get_historical_data(symbol, timeframe)
                if df.empty:
                    print(f"Не удалось получить данные для {symbol} на таймфрейме {timeframe}")
                    continue

                # Проводим технический анализ
                analyzer = TechnicalAnalyzer(df)
                analysis_results[timeframe] = analyzer.analyze_timeframe(timeframe)
            except Exception as e:
                print(f"Ошибка при анализе {symbol} на таймфрейме {timeframe}: {str(e)}")
                continue

        if analysis_results:
            # Отправляем результаты в Telegram только если есть что отправлять
            await self.telegram_notifier.send_analysis(symbol, analysis_results)
        else:
            print(f"Не удалось получить результаты анализа для {symbol}")

    async def analyze_all_symbols(self):
        """
        Анализ всех доступных символов
        """
        symbols = self.bybit_client.get_all_symbols()
        for symbol in symbols:
            print(f"Анализ {symbol}...")
            await self.analyze_symbol(symbol)
            await asyncio.sleep(1)  # Задержка между запросами

async def main():
    analyzer = CryptoAnalyzer()
    while True:
        try:
            # Отправляем уведомление о начале цикла
            await analyzer.telegram_notifier.send_notification("🔄 Начинаем новый цикл анализа...")
            print("Начинаем новый цикл анализа...")
            
            await analyzer.analyze_all_symbols()
            
            # Отправляем уведомление о завершении цикла
            next_cycle_time = datetime.now() + timedelta(hours=2)
            next_cycle_str = next_cycle_time.strftime("%H:%M:%S")
            await analyzer.telegram_notifier.send_notification(
                f"✅ Анализ завершен!\n"
                f"Следующий цикл начнется в {next_cycle_str}"
            )
            print("Анализ завершен. Ожидание следующего цикла через 6 часа...")
            
            await asyncio.sleep(21600)  # Ожидание 6 час (21600 секунд)
        except Exception as e:
            error_message = f"Произошла ошибка: {str(e)}"
            print(error_message)
            print("Повторная попытка через 5 минут...")
            await analyzer.telegram_notifier.send_notification(f"⚠️ {error_message}\nПовторная попытка через 5 минут...")
            await asyncio.sleep(300)  # Ожидание 5 минут при ошибке

if __name__ == "__main__":
    print("Запуск бота технического анализа...")
    asyncio.run(main())
    
    # Планируем регулярный анализ каждые 2 часа
    schedule.every(6).hours.do(asyncio.run(main))
    
    while True:
        schedule.run_pending()
        time.sleep(60) 