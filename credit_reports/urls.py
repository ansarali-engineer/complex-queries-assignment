from django.urls import path

from django.urls import path
from .views import credit_summary

urlpatterns = [
    path('credit_summary/',credit_summary,name='credit_summary'
    ),
]