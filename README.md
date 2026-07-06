# Бот-конвертер валют

Telegram-бот на Python и aiogram 3. Пользователь выбирает валюту исходной
цены, вводит стоимость товара и получает пересчёт в рубли, доллары,
индонезийские рупии и китайские юани.

Курсы по умолчанию:

- 1 USD = 82 RUB
- 1 USD = 17 400 IDR
- 1 CNY = 12 RUB

Каждый пользователь может задать собственные курсы. Они сохраняются в
локальной базе `rates.db` и не пропадают после перезапуска бота.

## Запуск

Нужен Python 3.11 или новее.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Откройте `.env` и вставьте токен, полученный у
[@BotFather](https://t.me/BotFather):

```dotenv
BOT_TOKEN=ваш_токен
```

Запустите бота:

```bash
python bot.py
```

Проверка расчётов:

```bash
python -m unittest -v
```
