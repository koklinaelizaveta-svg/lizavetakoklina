# TaskMind — MVP пакет

## Запуск backend
```bash
cd backend
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
# Swagger UI: http://localhost:8000/docs
# ReDoc:      http://localhost:8000/redoc
# OpenAPI:    http://localhost:8000/openapi.json
```

## Просмотр OpenAPI вручную
Файл: `openapi/openapi.yaml` (соответствует авто-генерации FastAPI).

## Запуск фронта (статический CDN React)
Откройте файл `frontend/index.html` в браузере (лучше через простой статический сервер, чтобы избежать CORS проблем в некоторых браузерах):
```bash
# из корня проекта
python -m http.server 5500
# затем откройте: http://localhost:5500/frontend/index.html
```
Убедитесь, что backend запущен на `http://localhost:8000` (настройка API-URL в index.html — константа `API`).

## Диаграммы
В каталоге `diagrams/`:
- `.mmd` — исходники Mermaid (откройте на https://mermaid.live для экспорта PNG/SVG).
- `.png` — плейсхолдеры с кодом диаграмм, чтобы можно было приложить в отчёт без рендера.

Список диаграмм: контекстная, последовательность, ER.

## Проверка сценариев
- Dashboard: выбор пользователя, создание задач, прогноз.
- Team Overview: аналитика загрузки, отправка уведомлений.

Удачи на защите проекта!
