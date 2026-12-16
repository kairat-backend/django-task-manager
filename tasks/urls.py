from django.urls import path
from .views import glav, add_task, complete_task, delete_task, update_task, restore_task, register_user, login_user, logout_user

urlpatterns = [
    path('', glav),
    path('add/', add_task),
    path('complete/<int:task_id>/', complete_task),
    path('delete/<int:task_id>/', delete_task),
    path('update/<int:task_id>/', update_task),
    path('restore/<int:task_id>/', restore_task),
    path('register/', register_user),
    path('login/', login_user),
    path('logout/', logout_user)
    ]