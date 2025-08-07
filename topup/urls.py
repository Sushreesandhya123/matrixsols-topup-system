from django.urls import path
from .views import TopUpAPIView, dashboard

urlpatterns = [
    path('api/topup/', TopUpAPIView.as_view(), name='topup_api'),
    path('dashboard/', dashboard, name='dashboard'),
]