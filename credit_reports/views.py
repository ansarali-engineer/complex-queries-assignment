
import re

from django.utils.dateparse import parse_date
from dateutil.relativedelta import relativedelta

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .repository import (
    get_credit_report,
    get_customer_loan_summary,
    get_customer_facility,
    get_twelve_month_trend,
    get_customer_reports_summary,
    get_partial_payments
)


cnic_pattern = re.compile(r'^TEST-\d{8}$')


@api_view(['GET'])
def credit_summary(request):

    cnic = request.query_params.get('cnic')
    report_date = request.query_params.get('report_date')

    if not cnic or not report_date:
        return Response(
            {
                "error": "cnic and report_date are required query parameters."
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    if not cnic_pattern.fullmatch(cnic):
        return Response(
            {
                "error": "invalid cnic format. expected e.g. TEST-00000004."
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        report_date = parse_date(report_date)
    except (ValueError, TypeError):
        report_date = None

    if report_date is None:
        return Response(
            {
                "error": "invalid report_date. expected format YYYY-MM-DD."
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    start_date = (
        report_date.replace(day=1) - relativedelta(months=11)
    )

    end_date = (
        report_date.replace(day=1) + relativedelta(months=1)
    )

    customer_summary = get_customer_loan_summary(cnic)

    if not customer_summary:
        return Response(
            {
                "error": "customer not found."
            },
            status=status.HTTP_404_NOT_FOUND
        )

    credit_report = get_credit_report(
        cnic,
        report_date
    )

    customer_facility = get_customer_facility(
        cnic,
        report_date
    )

    monthly_trend = get_twelve_month_trend(
        cnic,
        start_date,
        end_date
    )

    reports_summary = get_customer_reports_summary(
        cnic,
        report_date
    )

    partial_payments = get_partial_payments(
    cnic,
    report_date)

    result = {
        "customer_summary": customer_summary,
        "credit_report": credit_report,
        "customer_facility": customer_facility,
        "monthly_trend": monthly_trend,
        "reports_summary": reports_summary,
        "partial_payments": partial_payments
    }

    return Response(
        {
            "success": True,
            "message": "credit report fetched successfully.",
            "data": result
        },
        status=status.HTTP_200_OK
    )


@api_view(['GET'])
def credit_report_readonly(request):

    cnic = request.query_params.get('cnic')
    report_date = request.query_params.get('report_date')

    if not cnic or not report_date:
        return Response(
            {"error": "cnic and report_date are required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not cnic_pattern.fullmatch(cnic):
        return Response(
            {"error": "invalid cnic format."},
            status=status.HTTP_400_BAD_REQUEST
        )

    report_date = parse_date(report_date)

    if report_date is None:
        return Response(
            {"error": "invalid report_date. expected YYYY-MM-DD."},
            status=status.HTTP_400_BAD_REQUEST
        )

    data = get_credit_report(cnic, report_date)

    return Response(
        {
            "success": True,
            "data": data
        },
        status=status.HTTP_200_OK
    )
