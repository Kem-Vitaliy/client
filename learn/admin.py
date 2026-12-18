from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Course, Lesson, Enrollment, Progress, Quiz


class Accounts(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Platform", {"fields": ("role",)}),)


admin.site.register(User, Accounts)
admin.site.register([Course, Lesson, Enrollment, Progress, Quiz])
