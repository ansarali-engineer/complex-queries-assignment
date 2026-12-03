from rest_framework import serializers


class CustomerSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField(read_only=True)
    cnic = serializers.RegexField(
        regex=r"^\d{5}-?\d{7}-?\d$",
        max_length=15,
    )
    customer_name = serializers.CharField(max_length=255)
    city = serializers.CharField(max_length=100, required=False, allow_blank=True, allow_null=True)
    monthly_income = serializers.DecimalField(
        max_digits=15, decimal_places=2, required=False, allow_null=True
    )