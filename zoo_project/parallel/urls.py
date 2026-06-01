from django.urls import path
from . import views

urlpatterns = [
    path('', views.parallel_demo, name='parallel_demo'),
    path('run/a/', views.run_task_a, name='parallel_task_a'),
    path('run/b/', views.run_task_b, name='parallel_task_b'),
    path('run/c/', views.run_task_c, name='parallel_task_c'),
]
