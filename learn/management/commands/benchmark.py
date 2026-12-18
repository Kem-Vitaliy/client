import sqlite3, timeit
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Compare query plans in an isolated SQLite database"

    def handle(self, *args, **kwargs):
        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE learn_course (id INTEGER PRIMARY KEY,title TEXT)")
        db.executemany(
            "INSERT INTO learn_course(title) VALUES (?)",
            [(f"Course {i}",) for i in range(30000)],
        )
        sql = "SELECT id FROM learn_course WHERE title='Course 28711'"
        for label in ["before", "after"]:
            if label == "after":
                db.execute("CREATE INDEX course_title ON learn_course(title)")
            print(label, db.execute("EXPLAIN QUERY PLAN " + sql).fetchone()[3])
            print(
                "100 lookups: %.3f ms"
                % (timeit.timeit(lambda: db.execute(sql).fetchall(), number=100) * 1000)
            )
        db.close()
