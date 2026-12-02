from django.contrib import admin
from django.urls import path

from apps.core import views
from apps.users import views as user_views

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.loginView, name='login'),
    path('logout', views.logoutView, name='logout'),

    path('perfil', views.userPanel, name='userPanel'),
    path('cambiar-password', views.changePassword, name='changePassword'),

    path('usuarios', user_views.users_panel, name='users_panel'),
    path('usuarios/crear', user_views.user_create, name='user_create'),
    path('usuarios/<int:user_id>/editar', user_views.user_edit, name='user_edit'),

    path('kanban/', views.kanban_board, name='kanban_board'),
    path('kanban/crear-tarea/', views.kanban_create_task, name='kanban_create_task'),
    path('kanban/update-status/', views.kanban_update_status, name='kanban_update_status'),
    path('kanban/feedback/<int:tarea_id>/', views.kanban_feedback_list, name='kanban_feedback_list'),
    path('kanban/feedback/', views.kanban_feedback_create, name='kanban_feedback_create'),
]
