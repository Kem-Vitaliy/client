# ОК20 · Варіант 3.4 · Етап 3
## Документація, тести та матеріали

Кєм Віталій · КН41-Ф

**Платформа онлайн-навчання · Семестр 7**

### Реалізація
OpenAPI: /schema/, Swagger UI: /docs/. POST /lessons/{id}/upload/ приймає multipart із полем file, GET /lessons/{id}/download/ повертає вкладення. Сутність Material пов’язана з Lesson як 1:1.

### Обґрунтування та навички
Перевіряються розмір до 20 МіБ, розширення, MIME та сигнатура. Це фільтр формату, без антивірусної перевірки. Навички: опис OpenAPI, інтеграційні тести з тимчасовим сховищем та побайтове порівняння результату.

### Перевірка
Відтворення: `python manage.py test learn -v 2`. Тести працюють в окремій тимчасовій БД.

### Протокол демонстрації

```text
python manage.py test learn.tests.Platform.test_files -v 1
Found 1 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
POST /lessons/1/upload/ 400
POST /lessons/1/upload/ 201
GET download 200 | bytes match
GET /docs/ 200 4652 bytes
GET /schema/ 200 17197 bytes
.
----------------------------------------------------------------------
Ran 1 test in 0.256s
OK
```
