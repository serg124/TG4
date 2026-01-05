# Crypto Technical Analysis Bot

Бот для технического анализа криптовалют с использованием Bybit API и отправкой результатов в Telegram.

## Функциональность

- Получение исторических данных с Bybit API
- Технический анализ для различных таймфреймов:
  - Краткосрочный (1h, 4h, 1d)
  - Среднесрочный (1w, 1M)
  - Долгосрочный (3M, 6M, 1y)
- Расчет технических индикаторов:
  - EMA (20, 50, 200)
  - RSI
  - MACD
- Автоматическая отправка результатов в Telegram
- Планировщик задач для регулярного анализа

## Установка

1. Клонируйте репозиторий:
```bash
git clone <repository-url>
cd crypto-analysis-bot
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Создайте файл `.env` и добавьте в него следующие переменные:
```
BYBIT_API_KEY=your_bybit_api_key
BYBIT_API_SECRET=your_bybit_api_secret
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
```

## Использование

1. Запустите бота:
```bash
python main.py
```

Бот будет:
- Сразу выполнять анализ всех доступных криптовалют
- Автоматически повторять анализ каждые 4 часа
- Отправлять результаты в указанный Telegram чат

## Структура проекта

- `main.py` - основной файл приложения
- `bybit_client.py` - класс для работы с Bybit API
- `technical_analysis.py` - класс для технического анализа
- `telegram_bot.py` - класс для работы с Telegram
- `.env` - файл с секретными ключами
- `requirements.txt` - зависимости проекта

## Требования

- Python 3.8+
- Доступ к Bybit API
- Telegram бот (получить токен у @BotFather) 