# ОК20 · Варіант 3.4 · Етап 6
## Ролі та доступ до навчання

Кєм Віталій · КН41-Ф

**Платформа онлайн-навчання · Семестр 7**

### Реалізація
Роль student отримує кожен новий користувач. В /admin/ суперкористувач задає teacher або admin та створює Quiz. Каталог і матеріали читають авторизовані користувачі. Викладач змінює власні курси, адміністратор — усі. POST /enroll/{course_id}/, GET та POST /quiz/{lesson_id}/ з answer фіксують прогрес.

### Обґрунтування та навички
401 означає відсутність чинної автентифікації, 403 — брак прав. JWT передається явно в Authorization, браузер не додає його автоматично, тому для API CSRF-токен не потрібен. Для admin з cookies CSRF активний. CLIENT_ORIGIN задає один дозволений origin. APP_ENV=prod вмикає HTTPS redirect і Secure cookies, потрібен TLS. Навички: об’єктні дозволи, RBAC, CORS.

### Перевірка
Відтворення: `python manage.py test learn -v 2`. Тести працюють в окремій тимчасовій БД.

### Протокол демонстрації

```text
python manage.py test learn.tests.Platform.test_roles -v 1
Found 1 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
Anonymous GET 401
student PATCH non-owned course 403
teacher PATCH non-owned course 403
admin PATCH non-owned course 200
Owner PATCH 200
Enrollment -> quiz -> progress: 1
CORS allowed 204 | foreign origin excluded
.
----------------------------------------------------------------------
Ran 1 test in 0.056s
OK
```
