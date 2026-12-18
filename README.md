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

## 2. REST API і зв’язки

Ресурси /courses/ і /lessons/ підтримують GET, POST та GET, PUT, PATCH, DELETE за /{id}/. Приклад: /courses/?search=Python&ordering=-title&limit=5&offset=0. Поля курсу: title, teacher. Урок: title, course, body.

Ліниве читання уроків створювало запит для кожного курсу. prefetch_related вибирає уроки одним запитом для всієї сторінки. Тест зіставляє SQL для дев’яти курсів. Навички: профілювання ORM, перевірка стану після CRUD і помилок 400/404.
Для локальної роздачі статичних файлів Swagger і admin: python manage.py runserver --insecure. Для продакшену використовуйте collectstatic і вебсервер.

## 3. Документація, тести та матеріали

OpenAPI: /schema/, Swagger UI: /docs/. POST /lessons/{id}/upload/ приймає multipart із полем file, GET /lessons/{id}/download/ повертає вкладення. Сутність Material пов’язана з Lesson як 1:1.

Перевіряються розмір до 20 МіБ, розширення, MIME та сигнатура. Це фільтр формату, без антивірусної перевірки. Навички: опис OpenAPI, інтеграційні тести з тимчасовим сховищем та побайтове порівняння результату.

## 4. Фонові задачі та оптимізація

POST /preview/ з полем video (11 символів ID YouTube) повертає 202. Повторний POST читає назву з кешу. Змінні: APP_ENV=dev або prod, HOSTS через кому, DB_PATH, STORAGE. Команда python manage.py benchmark порівнює плани точного пошуку /courses/?exact=Python на 30 000 рядків.

ThreadPoolExecutor виконує oEmbed поза потоком запиту. Тайм-аути 2/4 с, кеш успіху 600 с, помилки 20 с. Кеш локальний для процесу. Індекс title прискорює рівність, але не пошук підрядка. Навички: EXPLAIN QUERY PLAN, ізоляція мережевих збоїв, аналіз часу.

## 5. JWT і керування сесіями

POST /register/ і /login/ приймають username та password (від 12 символів). Передайте Authorization: Bearer <access>. POST /refresh/ приймає refresh та повертає нову пару. POST /logout/ потребує access і останній refresh.

Django хешує паролі PBKDF2 з сіллю. Access діє 5 хв, refresh — добу. Ротація додає старий refresh до чорного списку. При виході відкликається sid, тож раніше видані access також перестають працювати. Ціна — запит до БД. Навички: ротація, відкликання та негативні тести JWT.

## 6. Ролі та доступ до навчання

Роль student отримує кожен новий користувач. В /admin/ суперкористувач задає teacher або admin та створює Quiz. Каталог і матеріали читають авторизовані користувачі. Викладач змінює власні курси, адміністратор — усі. POST /enroll/{course_id}/, GET та POST /quiz/{lesson_id}/ з answer фіксують прогрес.

401 означає відсутність чинної автентифікації, 403 — брак прав. JWT передається явно в Authorization, браузер не додає його автоматично, тому для API CSRF-токен не потрібен. Для admin з cookies CSRF активний. CLIENT_ORIGIN задає один дозволений origin. APP_ENV=prod вмикає HTTPS redirect і Secure cookies, потрібен TLS. Навички: об’єктні дозволи, RBAC, CORS.
### Налаштування GitHub OAuth
1. На https://github.com/settings/developers створіть OAuth App. Homepage: http://127.0.0.1:8000/ ; callback: http://127.0.0.1:8000/oauth/callback/ .
2. Задайте GITHUB_ID, GITHUB_SECRET у середовищі процесу. CALLBACK має точно збігатися з адресою застосунку. Перезапустіть сервер, відкрийте /oauth/start/ та підтвердьте вхід. Результат — пара JWT у JSON. Не показуйте токени у відео.
3. У prod використовуйте HTTPS, сховище секретів і обмеження запиту 22 МіБ на проксі. Для ротації створіть другий секрет GitHub, оновіть оточення, перевірте вхід, відкличте старий. Заміна SECRET_KEY анулює JWT та сесії. Не журналюйте коди callback.
4. Перевірка: без конфігурації очікуйте 503, повторний state дає 400, недоступний провайдер дає 502. Автотест підмінює відповіді GitHub. Документація: https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps

## 7. GitHub OAuth і валідація

Реалізовано Authorization Code Flow через /oauth/start/ та /oauth/callback/. Ключ зв’язку — унікальний GitHub ID. Тест підміняє відповіді провайдера, перевіряє виданий JWT та повтор callback. Реальний вхід потребує GITHUB_ID і GITHUB_SECRET.

Одноразовий state прив’язаний до сесії, PKCE S256 захищає обмін коду. Серіалізатори відкидають зайві поля. Ліміти 22 МіБ на запит та 20 МіБ на файл. DEBUG вимкнений. Навички: контроль стану OAuth, ротація секретів, негативні перевірки.

## Вебінтерфейс Lector

Після запуску `python manage.py runserver --insecure` відкрийте http://127.0.0.1:8000/.
У браузері є каталог, фільтри, запис на курс, уроки, тести, прогрес, завантаження PDF/MP4, управління курсами та ролями, фоновий запит медіаданих.

Для локальної демонстрації створіть три облікові записи (demo_student, demo_teacher, demo_admin) і зразки курсів:

```powershell
$env:LECTOR_DEMO_PASSWORD = "your-local-demo-password"
python manage.py demo
```

Команда дозволена лише поза APP_ENV=prod. Використовуйте унікальний пароль (від 12 символів) та окрему демонстраційну БД. Для GitHub-входу налаштуйте GITHUB_ID і GITHUB_SECRET як описано вище.
