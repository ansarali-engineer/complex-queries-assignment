from django.urls import path

from django.urls import path
from .views import credit_summary,credit_report_readonly

urlpatterns = [
    path('credit_summary/',credit_summary,name='credit_summary'
    ),
    path('credit_report_readonly/',credit_report_readonly, name='credit_report_readonly'
    ),
]