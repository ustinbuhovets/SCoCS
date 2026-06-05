from django.urls import path, re_path
from . import views

urlpatterns = [
    # Home
    path('', views.home, name='home'),

    # Animals — с использованием регулярных выражений (re_path)
    path('animals/', views.animal_list, name='animal_list'),
    re_path(r'^animals/(?P<pk>[0-9]+)/$', views.animal_detail, name='animal_detail'),
    path('animals/create/', views.animal_create, name='animal_create'),
    re_path(r'^animals/(?P<pk>[0-9]+)/edit/$', views.animal_update, name='animal_update'),
    re_path(r'^animals/(?P<pk>[0-9]+)/delete/$', views.animal_delete, name='animal_delete'),

    # Premises
    path('premises/', views.premises_list, name='premises_list'),
    re_path(r'^premises/(?P<pk>[0-9]+)/$', views.premises_detail, name='premises_detail'),

    # Staff
    path('staff/', views.staff_list, name='staff_list'),
    path('staff/my-animals/', views.staff_my_animals, name='staff_my_animals'),

    # Feeding schedule
    re_path(
        r'^animals/(?P<animal_pk>[0-9]+)/feeding/add/$',
        views.feeding_schedule_create,
        name='feeding_schedule_create'
    ),

    # Statistics
    path('statistics/', views.statistics_view, name='statistics'),
    # График matplotlib (генерируется на сервере, отдаётся как PNG)
    path('statistics/chart.png', views.statistics_chart_png, name='statistics_chart'),
]
