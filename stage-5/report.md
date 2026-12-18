# ОК20 · Варіант 3.4 · Етап 5
## JWT і керування сесіями

Кєм Віталій · КН41-Ф

**Платформа онлайн-навчання · Семестр 7**

### Реалізація
POST /register/ і /login/ приймають username та password (від 12 символів). Передайте Authorization: Bearer <access>. POST /refresh/ приймає refresh та повертає нову пару. POST /logout/ потребує access і останній refresh.

### Обґрунтування та навички
Django хешує паролі PBKDF2 з сіллю. Access діє 5 хв, refresh — добу. Ротація додає старий refresh до чорного списку. При виході відкликається sid, тож раніше видані access також перестають працювати. Ціна — запит до БД. Навички: ротація, відкликання та негативні тести JWT.

### Перевірка
Відтворення: `python manage.py test learn -v 2`. Тести працюють в окремій тимчасовій БД.

### Протокол демонстрації

```text
python manage.py test learn.tests.Platform.test_session -v 1
Found 1 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
POST /register/ 201
Password hash: pbkdf2_sha256
POST /login/ 200
POST /refresh/ 200
POST /refresh/ 401
POST /logout/ 201
GET /courses/ after logout 401
POST /refresh/ 401
.
----------------------------------------------------------------------
Ran 1 test in 2.835s
OK
```
