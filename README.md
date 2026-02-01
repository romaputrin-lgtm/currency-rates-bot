# Currency Rates Bot 💱

Telegram бот для получения актуальных курсов валют Центрального Банка России.

## Возможности

- 📊 Получение текущих курсов USD, EUR, CNY
- 🔔 Ежедневная рассылка курсов в 9:00 по Москве
- 📈 Данные напрямую с API ЦБ РФ

## Команды

| Команда | Описание |
|---------|----------|
| `/start` | Подписаться на ежедневную рассылку |
| `/rates` | Получить текущие курсы валют |
| `/stop` | Отписаться от рассылки |
| `/help` | Справка по командам |

## Установка

### Требования

- Python 3.11+
- Telegram Bot Token (получить у [@BotFather](https://t.me/BotFather))

### Локальный запуск

1. Клонируйте репозиторий:
```bash
git clone https://github.com/romaputrin-lgtm/currency-rates-bot.git
cd currency-rates-bot
```

2. Создайте виртуальное окружение:
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
```

3. Установите зависимости:
```bash
pip install -r requirements.txt
```

4. Установите переменную окружения:
```bash
export BOT_TOKEN="your_bot_token_here"  # Linux/macOS
set BOT_TOKEN=your_bot_token_here       # Windows
```

5. Запустите бота:
```bash
python -m bot.main
```

### Docker

```bash
# Создайте .env файл
echo "BOT_TOKEN=your_bot_token_here" > .env

# Запустите через Docker Compose
docker-compose up -d
```

## Структура проекта

```
currency-rates-bot/
├── bot/
│   ├── __init__.py
│   ├── main.py           # Точка входа
│   ├── handlers.py       # Обработчики команд
│   ├── scheduler.py      # Планировщик рассылки
│   └── services/
│       └── cbr_api.py    # Клиент API ЦБ РФ
├── config.py             # Конфигурация
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Технологии

- **aiogram 3.x** - асинхронный фреймворк для Telegram ботов
- **httpx** - асинхронный HTTP клиент
- **APScheduler** - планировщик задач
- **API ЦБ РФ** - источник данных о курсах валют

## Лицензия

MIT License
