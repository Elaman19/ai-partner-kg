# Сайт AI-услуг для бизнеса в Бишкеке

Django-приложение на русском и кыргызском. В нём:
- лендинг с услугами, нишами, пакетами и FAQ;
- **живое AI-демо**: чат с ассистентом вымышленной стоматологии, учебного центра или магазина;
- **квиз «AI-аудит»**: расчёт потерь и персональный план от Claude;
- **заявки**: сохраняются в админке Django и приходят в Telegram.

Анализ рынка и каталог услуг: [docs/services-analysis.md](docs/services-analysis.md).

## Запуск локально

Нужен Python 3.12. Виртуальное окружение уже создано в `.venv`. Если его нет, создайте заново:

```powershell
py -3.9 -m uv venv --python 3.12 .venv
```

```powershell
py -3.9 -m uv pip install --python .venv\Scripts\python.exe -r requirements-dev.txt
```

Дальше:

```powershell
copy .env.example .env
```

```powershell
.venv\Scripts\python.exe manage.py migrate
```

```powershell
.venv\Scripts\python.exe manage.py createsuperuser
```

```powershell
.venv\Scripts\uvicorn.exe config.asgi:application --reload --port 8000
```

Сайт: http://localhost:8000. Админка с заявками и демо-диалогами: http://localhost:8000/admin/.

### Ключ Claude API

Демо-чат и AI-план работают через Claude API. Получить доступ можно двумя способами:
- `ant auth login`: вход через браузер в аккаунт Claude Console, ключ создавать не нужно;
- или ключ из Claude Console в `.env`: `ANTHROPIC_API_KEY=...`.

Без ключа сайт работает, но демо и AI-план показывают вежливое сообщение об ошибке.

Модель задаётся в `DEMO_MODEL` (по умолчанию `claude-opus-5-5`). Если демо-трафик станет дорогим, поставьте `claude-haiku-5-5`. Лимиты защищают бюджет: `AI_LIMIT_PER_IP_HOUR` и `AI_DAILY_LIMIT`.

### Telegram-уведомления

1. Создайте бота у @BotFather и скопируйте токен в `TELEGRAM_BOT_TOKEN`.
2. Напишите боту любое сообщение и откройте `https://api.telegram.org/bot<TOKEN>/getUpdates`. Число в `chat.id` пропишите в `TELEGRAM_CHAT_ID`.

## Где что менять

| Что | Файл |
|---|---|
| Услуги, ниши, цены, FAQ, пакеты | `core/content.py` |
| Тексты интерфейса (RU/KY) | `core/i18n.py` |
| Демо-боты: прайсы и правила | `demo/prompts/*.md` |
| Вопросы аудита | `audit/questions.py` |
| Формулы расчёта аудита | `audit/scoring.py` |
| Промпт AI-плана | `audit/views.py` (`PLAN_SYSTEM`) |
| Дизайн | `static/css/site.css` |
| Бренд и контакты | `.env` (`SITE_NAME`, `CONTACT_*`) |

**Кыргызские тексты нужно вычитать носителю языка перед запуском.**

## Тесты

```powershell
.venv\Scripts\python.exe -m pytest -q
```

## Продакшен (кратко)

- `DEBUG=false`, длинный `SECRET_KEY`, `ALLOWED_HOSTS` и `CSRF_TRUSTED_ORIGINS` с вашим доменом.
- PostgreSQL через `DATABASE_URL`, статику собрать командой `manage.py collectstatic` (её раздаёт whitenoise).
- Запуск: `uvicorn config.asgi:application --workers 2` за nginx. Для стриминга в nginx нужно `proxy_buffering off`, а в `.env` — `TRUST_X_FORWARDED_FOR=true`.
- При нескольких воркерах подключите Redis в `CACHES`, иначе лимиты будут считаться отдельно в каждом процессе.
