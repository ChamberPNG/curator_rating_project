Curator Rating API — Система учёта рейтинга кураторов учебных групп

Бэкенд-сервис для автоматизации оценки работы кураторов учебных групп: фиксации мероприятий, модерации отчётов и прозрачного расчёта итогового рейтинга с учётом весовых коэффициентов.

Стек технологий
- Язык и фреймворк: Python 3, FastAPI, SQLAlchemy, Pydantic
- База данных: MySQL 8.0 (развёртывание в Docker)
- Тестирование и документация: Pytest, Swagger (OpenAPI), Postman

Структура репозитория
- app — исходный код API, модели БД (models.py), схемы валидации (schemas.py) и логика расчёта рейтинга (main.py)
- tests — интеграционные автотесты (pytest)
- postman/collection.json — экспортированная коллекция запросов для Postman
- docs — презентация проекта для защиты
- docker-compose.yml — конфигурация для запуска контейнера MySQL 8.0
- .env — переменные окружения для подключения к базе данных

--Инструкция по запуску--

1. Клонирование репозитория
git clone https://github.com/ChamberPNG/curator_rating_project.git
cd curator-rating


2. Запуск базы данных MySQL в Docker
В корне репозитория уже подготовлен общий файл .env (используется порт 3307 для избежания конфликтов с локальным MySQL):
docker-compose up -d

3. Установка зависимостей Python
Для Windows:
powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt

Для Linux / macOS:
bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt


4. Запуск сервера приложения
python -m uvicorn app.main:app --reload

После запуска интерактивная документация Swagger будет доступна в браузере по адресу: http://127.0.0

Тестирование

Автотесты (pytest)
python -m pytest


Ручное тестирование в Postman
1. Импортируйте файл postman/collection.json в Postman.
2. Убедитесь, что в переменных коллекции (Variables) указан baseUrl = http://127.0.0.1:8000
3. Выполните запросы по порядку для проверки полного цикла работы:
   - POST /curators — добавление куратора и учебной группы
   - POST /criteria — создание критерия оценки с базовым баллом и весом
   - POST /activities — отправка отчёта об активности (статус pending)
   - PATCH /activities/{activity_id}/status — подтверждение отчёта ("approved")
   - GET /rating — получение итогового рейтинга кураторов
