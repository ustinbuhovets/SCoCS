from django.urls import path, re_path
from . import views

urlpatterns = [
    path('animals/', views.api_animals, name='api_animals'),
    re_path(r'^animals/(?P<pk>[0-9]+)/$', views.api_animal_detail, name='api_animal_detail'),
    path('statistics/', views.api_statistics, name='api_statistics'),
    path('weather/', views.api_weather, name='api_weather'),
    path('wikipedia/', views.api_wikipedia, name='api_wikipedia'),
]
