# ОК20 · Варіант 3.4 · Етап 7
## GitHub OAuth і валідація

Кєм Віталій · КН41-Ф

**Платформа онлайн-навчання · Семестр 7**

### Реалізація
Реалізовано Authorization Code Flow через /oauth/start/ та /oauth/callback/. Ключ зв’язку — унікальний GitHub ID. Тест підміняє відповіді провайдера, перевіряє виданий JWT та повтор callback. Реальний вхід потребує GITHUB_ID і GITHUB_SECRET.

### Обґрунтування та навички
Одноразовий state прив’язаний до сесії, PKCE S256 захищає обмін коду. Серіалізатори відкидають зайві поля. Ліміти 22 МіБ на запит та 20 МіБ на файл. DEBUG вимкнений. Навички: контроль стану OAuth, ротація секретів, негативні перевірки.

### Перевірка
Відтворення: `python manage.py test learn -v 2`. Тести працюють в окремій тимчасовій БД.

### Протокол демонстрації

```text
python manage.py test learn.tests.Platform.test_security -v 1
Found 1 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
Mass assignment -> 400 | no account created
Oversized request -> 413
OAuth mock | GET /oauth/start/ 302 PKCE S256
Callback 200 | replay 400 | new role: student
Issued JWT -> GET /courses/ 200
.
----------------------------------------------------------------------
Ran 1 test in 0.123s
OK
```
