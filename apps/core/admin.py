from django.contrib import admin

from .models import Feedback, Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('name', 'description')
    list_per_page = 25


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('id', 'task', 'user', 'created_at')
    search_fields = ('task__name', 'user__username', 'comment')
    list_filter = ('created_at',)
    list_per_page = 25
