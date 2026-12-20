Curator Rating API — Система учёта рейтинга кураторов учебных групп

Веб-приложение (REST API + веб-интерфейс) для автоматизации оценки работы кураторов учебных групп: фиксации мероприятий, модерации отчётов и прозрачного расчёта итогового рейтинга с учётом весовых коэффициентов.

Стек технологий
- Backend: Python 3, FastAPI, SQLAlchemy, Pydantic
- Frontend: HTML5, CSS3, Vanilla JavaScript (Fetch API)
- База данных: MySQL 8.0 (развёртывание в Docker)
- Тестирование и документация: Pytest, Swagger (OpenAPI), Postman

Структура репозитория
- app/ — исходный код API, модели БД (models.py), схемы валидации (schemas.py) и логика расчёта рейтинга (main.py)
- static/ — веб-интерфейс приложения (index.html)
- tests/ — интеграционные автотесты (pytest)
- postman/collection.json — экспортированная коллекция запросов для Postman
- docs — презентация проекта для защиты
- docker-compose.yml — конфигурация для запуска контейнера MySQL 8.0
- .env — переменные окружения для подключения к базе данных

Инструкция по запуску

1. Клонирование репозитория

git clone https://github.com
cd curator_rating_project


2. Запуск базы данных MySQL в Docker
В корне репозитория уже подготовлен общий файл .env (используется порт 3307 для избежания конфликтов с локальным MySQL)

docker-compose up -d

(Подождите 10–15 секунд, пока база данных внутри контейнера завершит инициализацию).

3. Установка зависимостей Python
Для Windows:

python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt


Для Linux / macOS:

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt


4. Запуск сервера приложения

python -m uvicorn app.main:app --reload

После запуска:
- Веб-интерфейс приложения: http://127.0.0.1:8000
- Интерактивная документация Swagger UI: http://127.0.0

Тестирование

Автотесты 
python -m pytest

Ручное тестирование в Postman
1. Импортируйте файл`postman/collection.json в Postman.
2. Убедитесь, что в переменных коллекции (Variables) указан baseUrl = http://127.0.0.1:8000.
3. Выполните запросы по порядку для проверки полного цикла работы (Create Curator -> Create Criterion -> Submit Activity -> Moderate Activity -> Get Rating).
