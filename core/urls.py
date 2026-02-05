from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('services/', views.services, name='services'),
    path('about/', views.about, name='about'),
    path('why-choose-us/', views.why_choose_us, name='why_choose_us'),
    path('trust-essentials/', views.trust_essentials, name='trust_essentials'),
    path('contact/', views.contact, name='contact'),
    path('cookies/', views.cookies, name='cookies'),
    path('legal/', views.legal, name='legal'),
    path('privacy/', views.privacy, name='privacy'),
    path('api/chat/', views.chat_api, name='chat_api'),
    path('api/chat/history/', views.chat_history, name='chat_history'),
]
