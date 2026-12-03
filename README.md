# Django Complex Queries Assignment

A Django REST Framework project that retrieves credit-report summaries and related loan information for customers. The application runs SQL queries against a MySQL database and exposes the results through a REST API.

## Features

- Customer loan summary
- Credit report lookup
- Customer facility and outstanding balance details
- Twelve-month monthly exposure trend
- Report availability and duplicate-report summary
- Partial installment payment reporting

## Requirements

- Python 3.12 or later
- Django
- Django REST Framework
- MySQL
- `mysqlclient` or another Django-compatible MySQL database driver
- `python-dateutil`

## Setup

1. Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Install the dependencies:

```powershell
pip install django djangorestframework mysqlclient python-dateutil
```

3. Create a MySQL database named `cbms_training` and ensure it contains the required `customers`, `loan_accounts`, `branches`, `banks`, `loan_products`, `monthly_credit_reports`, `loan_installments`, and `repayment_allocations` tables.

4. Update the database and security settings in `config/settings.py` for your environment.

5. Apply migrations:

```powershell
python manage.py migrate
```

6. Start the development server:

```powershell
python manage.py runserver
```

## API Endpoint

### Credit Summary

```text
GET /api/credit_summary/
```

Query parameters:

| Parameter | Required | Format | Example |
| --- | --- | --- | --- |
| `cnic` | Yes | `TEST-` followed by eight digits | `TEST-00000004` |
| `report_date` | Yes | `YYYY-MM-DD` | `2024-01-31` |

Example request:

```text
GET /api/credit_summary/?cnic=TEST-00000004&report_date=2024-01-31
```

The response includes customer loan totals, credit-report records, facility details, monthly exposure trends, report summaries, and partial payment records.

## Project Structure

```text
config/          Django project settings and root URLs
credit_reports/  Credit summary API, SQL repository, and routes
customers/       Customer application
manage.py        Django management entry point
```

## Testing

Run the Django test suite with:

```powershell
python manage.py test
```

## Notes

The project currently uses MySQL-specific SQL, including CTEs, window functions, `DATE_FORMAT`, and `GREATEST`. Keep the application connected to a compatible MySQL database.
