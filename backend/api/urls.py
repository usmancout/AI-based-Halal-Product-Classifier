from django.urls import path
from . import views

urlpatterns = [
    path('verify-ecode/', views.verify_ecode, name='verify_ecode'),
    path('verify-barcode/', views.verify_barcode, name='verify_barcode'),
    path('analyze-ingredients/', views.analyze_ingredients, name='analyze_ingredients'),
    path('detect-logo/', views.detect_logo, name='detect_logo'),
    path('chatbot/', views.chatbot, name='chatbot'),
    path('chatbot/suggestions/', views.chatbot_suggestions, name='chatbot_suggestions'),
]

