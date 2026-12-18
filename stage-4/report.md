# ОК20 · Варіант 3.4 · Етап 4
## Фонові задачі та оптимізація

Кєм Віталій · КН41-Ф

**Платформа онлайн-навчання · Семестр 7**

### Реалізація
POST /preview/ з полем video (11 символів ID YouTube) повертає 202. Повторний POST читає назву з кешу. Змінні: APP_ENV=dev або prod, HOSTS через кому, DB_PATH, STORAGE. Команда python manage.py benchmark порівнює плани точного пошуку /courses/?exact=Python на 30 000 рядків.

### Обґрунтування та навички
ThreadPoolExecutor виконує oEmbed поза потоком запиту. Тайм-аути 2/4 с, кеш успіху 600 с, помилки 20 с. Кеш локальний для процесу. Індекс title прискорює рівність, але не пошук підрядка. Навички: EXPLAIN QUERY PLAN, ізоляція мережевих збоїв, аналіз часу.

### Перевірка
Відтворення: `python manage.py test learn -v 2`. Тести працюють в окремій тимчасовій БД.

### Протокол демонстрації

```text
python manage.py test learn.tests.Platform.test_preview -v 1
Found 1 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
POST /preview/ 202 | pending | mocked worker
oEmbed mock | cache hit | jobs: 1
timeout mock -> unavailable
.
----------------------------------------------------------------------
Ran 1 test in 0.014s
OK
before SCAN learn_course
100 lookups: 162.425 ms
after SEARCH learn_course USING COVERING INDEX course_title (title=?)
100 lookups: 0.238 ms
```
