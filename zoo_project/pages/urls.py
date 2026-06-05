from django.urls import path, re_path
from . import views

urlpatterns = [
    path('about/', views.about, name='about'),
    path('news/', views.news_list, name='news_list'),
    re_path(r'^news/(?P<pk>[0-9]+)/$', views.news_detail, name='news_detail'),
    path('glossary/', views.glossary, name='glossary'),
    path('contacts/', views.contacts, name='contacts'),
    path('privacy/', views.privacy, name='privacy'),
    path('vacancies/', views.vacancies, name='vacancies'),
    path('reviews/', views.reviews, name='reviews'),
    path('promo/', views.promo, name='promo'),
    path('tickets/buy/', views.buy_ticket, name='buy_ticket'),
    path('tickets/my/', views.my_tickets, name='my_tickets'),
    re_path(r'^tickets/(?P<pk>[0-9]+)/edit/$', views.ticket_update, name='ticket_update'),
    re_path(r'^tickets/(?P<pk>[0-9]+)/cancel/$', views.ticket_cancel, name='ticket_cancel'),
]
