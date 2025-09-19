# chatbot/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.chat_widget_template, name='chat_page'),      # optional
    path('api/message/', views.api_message, name='chat_api'),
    path('api/categories/', views.api_categories, name='chat_categories'),
    path('api/products/', views.api_products, name='chat_products'),
]
