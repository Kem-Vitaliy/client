# Lector · ОК20 / 3.4
Платформа онлайн-навчання. Python 3.11, Django REST Framework, SQLite.


### Запуск у PowerShell
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(64))"
python manage.py migrate
python manage.py test learn -v 2
python -m ruff check .
python -m ruff format --check . --exclude migrations
python manage.py runserver
```
Залишайте SECRET_KEY сталим між запусками. Локальна адреса http://127.0.0.1:8000/health.
Для адміністратора виконайте `python manage.py createsuperuser` і відкрийте /admin/.
Початкові етапи без авторизації запускайте лише локально.

### ER
```mermaid
erDiagram
 USER ||--o{ COURSE : teaches
 COURSE ||--o{ LESSON : contains
 COURSE ||--o{ ENROLLMENT : accepts
 USER ||--o{ ENROLLMENT : joins
 USER ||--o{ PROGRESS : completes
 LESSON ||--o{ PROGRESS : tracked
 LESSON ||--o| QUIZ : tests
 COURSE { int id PK
 int teacher_id FK
 string title }
 LESSON { int id PK
 int course_id FK
 string title }
 ENROLLMENT { int student_id FK
 int course_id FK }
 PROGRESS { int student_id FK
 int lesson_id FK }
 QUIZ { int lesson_id FK
 string question
 string answer }
```


## 1. Архітектура та модель даних

Створено моноліт Django. GET /health читає кількість курсів через сервіс і репозиторій. Міграція створює сім сутностей, ER-діаграма є у README. Форматування та аналіз виконує Ruff.

ORM ізольовано в репозиторії, сервіс формує результат. PROTECT зберігає курси при спробі вилучити автора, а унікальні пари забороняють дублювати запис і прогрес. Навички: моделювання зв’язків, міграції, перевірка стану БД.
