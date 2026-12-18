import os

from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from learn.models import Course, Lesson, Quiz, User


class Command(BaseCommand):
    help = "Create local demo accounts and sample courses."

    def handle(self, *args, **options):
        password = os.environ.get("LECTOR_DEMO_PASSWORD", "")
        if settings.PROD or len(password) < 12:
            raise CommandError("Use dev and set LECTOR_DEMO_PASSWORD (12+ characters).")
        people = {}
        for role in ("student", "teacher", "admin"):
            user, created = User.objects.get_or_create(
                username=f"demo_{role}", defaults={"role": role}
            )
            if not created and user.role != role:
                raise CommandError(f"Existing demo_{role} has a different role.")
            if created:
                user.set_password(password)
                user.save()
            people[role] = user

        courses = [
            (
                "Основи Python",
                [
                    (
                        "Змінні та типи даних",
                        "Python підтримує цілі числа, рядки та логічні значення. Функція print() виводить дані на екран.",
                        "Яка функція виводить значення на екран?",
                        "print",
                    ),
                    (
                        "Умови та цикли",
                        "if перевіряє умову, а for дозволяє перебирати елементи.",
                        "Яке ключове слово починає умовний оператор?",
                        "if",
                    ),
                ],
            ),
            (
                "Веброзробка: HTML і CSS",
                [
                    (
                        "Будова вебсторінки",
                        "HTML описує структуру сторінки. CSS визначає її зовнішній вигляд.",
                        "Що описує структуру вебсторінки?",
                        "HTML",
                    ),
                    (
                        "Стилі та адаптивність",
                        "Медіазапити дозволяють змінювати стилі залежно від розміру екрана.",
                        "Якою мовою задають стилі?",
                        "CSS",
                    ),
                ],
            ),
            (
                "Бази даних та SQL",
                [
                    (
                        "Таблиці та ключі",
                        "Первинний ключ однозначно ідентифікує запис таблиці.",
                        "Який ключ ідентифікує запис?",
                        "первинний",
                    ),
                    (
                        "Запити SELECT",
                        "SELECT отримує дані з таблиці. WHERE фільтрує записи.",
                        "Яке слово SQL фільтрує записи?",
                        "WHERE",
                    ),
                ],
            ),
        ]
        for title, lessons in courses:
            course, _ = Course.objects.get_or_create(
                title=title, teacher=people["teacher"]
            )
            for title, body, question, answer in lessons:
                lesson, _ = Lesson.objects.get_or_create(
                    course=course, title=title, defaults={"body": body}
                )
                Quiz.objects.get_or_create(
                    lesson=lesson, defaults={"question": question, "answer": answer}
                )
        self.stdout.write(self.style.SUCCESS("Demo accounts and courses are ready."))
