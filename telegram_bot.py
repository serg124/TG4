from telegram import Bot
import os
from dotenv import load_dotenv

load_dotenv()

class TelegramNotifier:
    def __init__(self):
        self.bot = Bot(token=os.getenv('TELEGRAM_BOT_TOKEN'))
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID')

    async def send_analysis(self, symbol: str, analysis_results: dict):
        """
        Отправка результатов анализа в Telegram
        """
        message = self._format_analysis_message(symbol, analysis_results)
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode='HTML'
            )
        except Exception as e:
            print(f"Error sending message to Telegram: {str(e)}")

    async def send_notification(self, message: str):
        """
        Отправка уведомления в Telegram
        """
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode='HTML'
            )
        except Exception as e:
            print(f"Error sending notification to Telegram: {str(e)}")

    def _format_analysis_message(self, symbol: str, analysis_results: dict) -> str:
        """
        Форматирование сообщения для Telegram
        """
        message = f"🤖 <b>Анализ <code>{symbol}</code></b>\n\n"
        
        # Группировка таймфреймов
        timeframes = {
            'Краткосрочный': ['1', '5', '15', '30', '60'],
            'Среднесрочный': ['240', 'D'],
            'Долгосрочный': ['W','M']
        }
        
        for period, tf_list in timeframes.items():
            message += f"📊 <b>{period}</b>\n"
            
            # Фильтруем результаты для текущего периода
            period_results = {tf: data for tf, data in analysis_results.items() if tf in tf_list}
            
            if period_results:
                # Определяем основной сигнал для периода
                main_signal = self._determine_main_signal(period_results)
                signal_emoji = self._get_trend_emoji(main_signal)
                message += f"Сигнал: {signal_emoji} <b>{main_signal}</b> {signal_emoji}\n"
                
                # Добавляем средние значения индикаторов
                avg_values = self._calculate_average_values(period_results)
                message += f"RSI: {avg_values['rsi']:.2f}\n"
                message += f"MACD: {avg_values['macd']:.8f}\n"
                message += f"Цена: {avg_values['price']:.8f}\n"
            else:
                message += "Нет данных\n"
            
            message += "\n"
        
        return message

    def _format_timeframe(self, tf: str) -> str:
        """
        Преобразование таймфрейма в читаемый формат
        """
        timeframe_map = {
            '1': '1 минута',
            '5': '5 минут',
            '15': '15 минут',
            '30': '30 минут',
            '60': '1 час',
            '240': '4 часа',
            'D': '1 день',
            'W': '1 неделя',
            'M': '1 месяц'
        }
        return timeframe_map.get(tf, tf)

    def _determine_main_signal(self, period_results: dict) -> str:
        """
        Определение основного сигнала для периода на основе всех таймфреймов
        """
        bullish_count = 0
        bearish_count = 0
        neutral_count = 0
        
        for data in period_results.values():
            if data['trend'] == "BULLISH":
                bullish_count += 1
            elif data['trend'] == "BEARISH":
                bearish_count += 1
            else:
                neutral_count += 1
        
        if bullish_count > bearish_count and bullish_count > neutral_count:
            return "BULLISH"
        elif bearish_count > bullish_count and bearish_count > neutral_count:
            return "BEARISH"
        else:
            return "NEUTRAL"

    def _get_trend_emoji(self, trend: str) -> str:
        """
        Получение эмодзи для тренда
        """
        if trend == "BULLISH":
            return "🚀"
        elif trend == "BEARISH":
            return "🐻"
        else:
            return "⚖️"

    def _get_signal_emoji(self, signal: str) -> str:
        """
        Получение эмодзи для сигнала
        """
        if signal in ["BULLISH", "OVERSOLD"]:
            return "🟢"
        elif signal in ["BEARISH", "OVERBOUGHT"]:
            return "🔴"
        else:
            return "⚪"

    def _calculate_average_values(self, period_results: dict) -> dict:
        """
        Расчет средних значений индикаторов для периода
        """
        values = {
            'rsi': [],
            'macd': [],
            'price': []
        }
        
        for data in period_results.values():
            values['rsi'].append(data['values']['rsi'])
            values['macd'].append(data['values']['macd'])
            values['price'].append(data['values']['price'])
        
        return {
            'rsi': sum(values['rsi']) / len(values['rsi']),
            'macd': sum(values['macd']) / len(values['macd']),
            'price': sum(values['price']) / len(values['price'])
        } 

    async def send_completion_notification(self):
        """
        Отправка уведомления о завершении анализа
        """
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text="✅ Анализ завершен!\nСледующий цикл начнется в HH:MM:SS",
                parse_mode='HTML'
            )
        except Exception as e:
            print(f"Error sending completion notification to Telegram: {str(e)}")

    async def send_error_notification(self, error_message: str):
        """
        Отправка уведомления о возникновении ошибки
        """
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=f"⚠️ Произошла ошибка: {error_message}\nПовторная попытка через 5 минут...",
                parse_mode='HTML'
            )
        except Exception as e:
            print(f"Error sending error notification to Telegram: {str(e)}") 