# Telegram-бот мебельного каталога

Бот показывает каталог мебели по категориям, стране производства и типу кухни. Пользователь смотрит фото, описание и контакты для заказа, а также экраны «О компании / Контакты» и «Сотрудничество». Администраторы добавляют категории и мебель, удаляют товары.

## Стек

- Python 3.11+
- aiogram 3
- SQLAlchemy 2, SQLite
- Alembic
- pydantic-settings (настройки из `.env`)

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

4. Создать файл `.env` по примеру `.env.example`, указать токен бота от `@BotFather`, ID администраторов через запятую и контакты для карточки товара и экранов «О компании» / «Сотрудничество»:

```env
BOT_TOKEN=ваш_токен
ADMIN_IDS=123456789,987654321
ORDER_CONTACTS=+7XXXXXXXXXX
WHATSAPP_URL=https://wa.me/7XXXXXXXXXX
TELEGRAM_URL=https://t.me/example
INSTAGRAM_URL=https://www.instagram.com/example/
```

- `ORDER_CONTACTS` — телефон для заказа.
- `WHATSAPP_URL`, `TELEGRAM_URL`, `INSTAGRAM_URL` — ссылки для карточки товара и информационных экранов. Если ссылка не заполнена, бот покажет «не указан».
- `DATABASE_URL` — необязательный адрес базы данных, например для Docker; по умолчанию используется `database.db` в корне проекта.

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

## Проверки

```bash
pip install -r requirements-dev.txt
ruff check .
mypy .
pytest -q
```

Те же проверки запускаются в GitHub Actions (`.github/workflows/ci.yml`).

## Запуск в Docker

1. Создайте `.env` по примеру `.env.example` и заполните значения.
2. Соберите и запустите контейнер:

```bash
docker compose up -d --build
```

База данных хранится в volume `bot_data` (`/data/database.db`), миграции и начальные категории применяются автоматически при старте.

## Структура проекта

```
furniture_telegram_bot/
├── handlers/
│   ├── admin/      # админ-панель
│   └── backend/    # основная логика бота
├── services/       # сервисный слой и внедрение зависимостей
├── database/       # работа с БД
├── keyboard/       # клавиатуры и callback-и
├── settings/       # конфигурация и логирование
├── states/         # состояния FSM
├── utils/          # вспомогательные утилиты
├── tests/          # pytest-тесты
├── .github/workflows/ci.yml
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml  # настройки ruff, mypy, pytest
└── main.py         # точка входа
```

## Важно

- Файл `.env` и файлы базы данных `*.db` добавлены в `.gitignore` и не попадают в репозиторий.
- Фотографии хранятся в Telegram по `file_id`. Такой `file_id` работает только с тем ботом, который его получил.
