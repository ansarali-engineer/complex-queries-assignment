
from rest_framework import serializers

class MonthlyCreditReportSerializer(serializers.Serializer):
    report_id = serializers.IntegerField(read_only=True)
    loan_id = serializers.IntegerField()
    reporting_date = serializers.DateField()
    received_at = serializers.DateTimeField()
    outstanding_balance = serializers.DecimalField(max_digits=15, decimal_places=2)
    overdue_amount = serializers.DecimalField(max_digits=15, decimal_places=2, default=0)
    dpd = serializers.IntegerField(default=0)
    reported_status = serializers.CharField(max_length=50)