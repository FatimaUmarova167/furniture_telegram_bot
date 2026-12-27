# Telegram-бот мебельного каталога

Бот показывает каталог мебели по категориям, стране производства и типу кухни. Пользователь смотрит фото, описание и контакты для заказа. Администраторы добавляют категории и мебель, удаляют товары.

## Стек

- Python 3.11+
- aiogram 3
- SQLAlchemy 2, SQLite
- python-dotenv

## Установка

1. Клонировать репозиторий и перейти в папку проекта:

```bash
git clone https://github.com/FatimaUmarova167/furniture_telegram_bot.git
cd furniture_telegram_bot
```

2. Создать виртуальное окружение и активировать его.

Windows (cmd):

```bat
python -m venv .venv
.venv\Scripts\activate
```

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Если PowerShell не даёт запустить скрипт, выполнить один раз в этом окне:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Linux или macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Установить зависимости:

```bash
pip install -r requirements.txt
```


4. Создать файл `.env` на основе `.env.example` и заполнить настройки:

```env
BOT_TOKEN=ваш_токен
ADMIN_IDS=123456789,987654321
ORDER_CONTACTS=+7XXXXXXXXXX
WHATSAPP_URL=https://wa.me/7XXXXXXXXXX
TELEGRAM_URL=https://t.me/username
INSTAGRAM_URL=https://www.instagram.com/example/
ABOUT_TEXT="Наш мебельный каталог предлагает мебель для вашего дома."
COOPERATION_TEXT="Мы открыты к сотрудничеству с поставщиками и партнёрами."
```

- `BOT_TOKEN` — токен бота, полученный через @BotFather.
- `ADMIN_IDS` — Telegram ID администраторов через запятую.
- `ORDER_CONTACTS` — контактный номер для заказа мебели.
- `WHATSAPP_URL`, `TELEGRAM_URL`, `INSTAGRAM_URL` — ссылки для связи с компанией.
- `ABOUT_TEXT` — описание компании.
- `COOPERATION_TEXT` — информация о сотрудничестве.

Замените примеры контактов и ссылок на реальные данные.

5. Создать таблицы и заполнить начальные категории:

```bash
alembic upgrade head
python -m database.seed
```

Файл базы `database.db` создаётся в корне проекта.

6. Запустить бота:

```bash
python main.py
```

## Команды

- `/start` — главное меню и регистрация пользователя
- `/admin_panel` — панель администратора, доступна только администраторам

## Структура проекта

```
furniture_telegram_bot/
├── handlers/
│   ├── admin/      # админ-панель
│   └── backend/    # основная логика бота
├── database/       # работа с БД
├── keyboard/       # клавиатуры и callback-и
├── settings/       # конфигурация
├── states/         # состояния FSM
├── utils/          # вспомогательные утилиты
└── main.py         # точка входа
```

## Важно

- Файл `.env` и файлы базы данных `*.db` добавлены в `.gitignore` и не попадают в репозиторий.
- Фотографии хранятся в Telegram по `file_id`. Такой `file_id` работает только с тем ботом, который его получил.
