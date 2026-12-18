# ОК20 · Варіант 3.4 · Етап 2
## REST API і зв’язки

Кєм Віталій · КН41-Ф

**Платформа онлайн-навчання · Семестр 7**

### Реалізація
Ресурси /courses/ і /lessons/ підтримують GET, POST та GET, PUT, PATCH, DELETE за /{id}/. Приклад: /courses/?search=Python&ordering=-title&limit=5&offset=0. Поля курсу: title, teacher. Урок: title, course, body.

### Обґрунтування та навички
Ліниве читання уроків створювало запит для кожного курсу. prefetch_related вибирає уроки одним запитом для всієї сторінки. Тест зіставляє SQL для дев’яти курсів. Навички: профілювання ORM, перевірка стану після CRUD і помилок 400/404.

### Перевірка
Відтворення: `python manage.py test learn -v 2`. Тести працюють в окремій тимчасовій БД.

### Протокол демонстрації

```text
python manage.py test learn.tests.Platform.test_crud learn.tests.Platform.test_queries -v 1
Found 2 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
POST /courses/ 201
GET 200 | PUT 200 | PATCH 200 | DELETE 204
POST invalid 400 Bad Request
POST /lessons/ 201
GET 200 | PUT 200 | PATCH 200 | DELETE 204
POST invalid 400 Bad Request
.9 courses | lazy SQL: 10 | prefetch + pagination SQL: 3
.
----------------------------------------------------------------------
Ran 2 tests in 0.095s
OK
```
