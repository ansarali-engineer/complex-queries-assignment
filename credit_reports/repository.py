
from django.db import connection


def execute_query(query, params=None):
    with connection.cursor() as cursor:
        cursor.execute(query, params or [])

        columns = [col[0] for col in cursor.description]

        return [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]


def get_credit_report(cnic, credit_report_date):

    query = """
        select
            c.customer_id,
            c.customer_name,
            c.cnic,
            la.loan_id,
            mcr.report_id,
            mcr.reporting_date,
            mcr.outstanding_balance
        from customers c
        inner join loan_accounts la
            on c.customer_id = la.customer_id
        inner join monthly_credit_reports mcr
            on la.loan_id = mcr.loan_id
        where c.cnic = %s
          and mcr.reporting_date >= %s
          and mcr.reporting_date < date_add(%s, interval 1 day)
        order by la.loan_id, mcr.reporting_date
    """

    return execute_query(
        query,
        [cnic, credit_report_date, credit_report_date]
    )


def get_customer_loan_summary(cnic):

    query = """
        select
            c.customer_id,
            c.customer_name,
            c.cnic,
            count(la.loan_id) as total_loans,
            coalesce(sum(la.sanctioned_limit), 0) as total_sanctioned_limit
        from customers c
        left join loan_accounts la
            on c.customer_id = la.customer_id
        where c.cnic = %s
        group by
            c.customer_id,
            c.customer_name,
            c.cnic
    """

    return execute_query(query, [cnic])


def get_customer_facility(cnic, credit_report_date):

    query = """
        with customer_loans as (
            select
                la.loan_id,
                la.customer_id,
                la.branch_id,
                la.product_id,
                la.sanctioned_limit,
                la.status,
                la.closed_date
            from loan_accounts la
            inner join customers c
                on la.customer_id = c.customer_id
            where c.cnic = %s
        ),

        ranked_snapshots as (
            select
                mcr.loan_id,
                mcr.report_id,
                mcr.reporting_date,
                mcr.outstanding_balance,

                row_number() over (
                    partition by mcr.loan_id
                    order by
                        mcr.reporting_date desc,
                        mcr.report_id desc
                ) as rn

            from monthly_credit_reports mcr
            inner join customer_loans cl
                on mcr.loan_id = cl.loan_id

            where mcr.reporting_date < date_add(%s, interval 1 day)
        )

        select
            cl.loan_id,
            c.customer_name,
            b.bank_name,
            bb.branch_name,
            lp.product_name,
            cl.sanctioned_limit,
            cl.status,
            cl.closed_date,
            rs.outstanding_balance,
            rs.reporting_date,

            case
                when rs.report_id is null then 'missing report'
                else 'report available'
            end as report_status

        from customer_loans cl

        inner join customers c
            on cl.customer_id = c.customer_id

        inner join branches bb
            on cl.branch_id = bb.branch_id

        inner join banks b
            on bb.bank_id = b.bank_id

        inner join loan_products lp
            on cl.product_id = lp.product_id

        left join ranked_snapshots rs
            on cl.loan_id = rs.loan_id
            and rs.rn = 1

        order by cl.loan_id
    """

    return execute_query(
        query,
        [cnic, credit_report_date]
    )


def get_twelve_month_trend(cnic, credit_report_start, credit_report_end):

    query = """
        with customer_loans as (
            select
                c.customer_id,
                c.customer_name,
                la.loan_id
            from customers c
            inner join loan_accounts la
                on c.customer_id = la.customer_id
            where c.cnic = %s
        ),

        ranked_snapshots as (
            select
                mcr.loan_id,
                mcr.reporting_date,
                mcr.outstanding_balance,

                row_number() over (
                    partition by
                        mcr.loan_id,
                        year(mcr.reporting_date),
                        month(mcr.reporting_date)
                    order by
                        mcr.reporting_date desc,
                        mcr.report_id desc
                ) as rn

            from monthly_credit_reports mcr

            inner join customer_loans cl
                on mcr.loan_id = cl.loan_id

            where mcr.reporting_date >= %s
              and mcr.reporting_date < %s
        ),

        monthly_customer_exposure as (
            select
                cl.customer_id,
                cl.customer_name,
                date_format(rs.reporting_date, '%%Y-%%m-01') as reporting_month,
                sum(rs.outstanding_balance) as total_outstanding_balance

            from customer_loans cl

            inner join ranked_snapshots rs
                on cl.loan_id = rs.loan_id

            where rs.rn = 1

            group by
                cl.customer_id,
                cl.customer_name,
                date_format(rs.reporting_date, '%%Y-%%m-01')
        )

        select
            customer_id,
            customer_name,
            reporting_month,
            total_outstanding_balance
        from monthly_customer_exposure
        order by reporting_month
    """

    return execute_query(
        query,
        [cnic, credit_report_start, credit_report_end]
    )


def get_customer_reports_summary(cnic, report_date):

    query = """
        with duplicate_reports as (
            select
                loan_id,
                count(*) as total_reports
            from monthly_credit_reports
            where reporting_date >= %s
              and reporting_date < date_add(%s, interval 1 day)
            group by loan_id
        ),

        missing_reports as (
            select
                la.loan_id,
                coalesce(dr.total_reports, 0) as total_reports

            from loan_accounts la

            inner join customers c
                on la.customer_id = c.customer_id

            left join duplicate_reports dr
                on la.loan_id = dr.loan_id

            where c.cnic = %s
        )

        select
            loan_id,
            total_reports,

            case
                when total_reports = 0 then 'missing report'
                else 'report available'
            end as report_status,

            case
                when total_reports = 0 then 'no report'
                when total_reports > 1 then 'duplicate'
                else 'unique'
            end as duplicate_status

        from missing_reports
        order by loan_id
    """

    return execute_query(
        query,
        [report_date, report_date, cnic]
    )


def get_partial_payments(cnic, report_date):

    query = """
        with installment_payments as (
            select
                li.installment_id,
                li.loan_id,
                li.due_date,
                li.due_amount,
                coalesce(
                    sum(
                        case
                            when r.payment_id is not null
                            then ra.allocated_amount
                            else 0
                        end
                    ), 0
                ) as paid_amount

            from loan_installments li

            left join repayment_allocations ra
                on li.installment_id = ra.installment_id

            left join repayments r
                on ra.payment_id = r.payment_id
                and r.payment_date < date_add(%s, interval 1 day)

            where li.due_date <= %s

            group by
                li.installment_id,
                li.loan_id,
                li.due_date,
                li.due_amount
        )

        select
            c.customer_id,
            c.customer_name,
            la.loan_id,
            ip.installment_id,
            ip.due_date,
            ip.due_amount,
            ip.paid_amount,

            greatest(
                ip.due_amount - ip.paid_amount, 0
            ) as remaining_amount,

            'partial payment' as payment_status

        from installment_payments ip

        inner join loan_accounts la
            on ip.loan_id = la.loan_id

        inner join customers c
            on la.customer_id = c.customer_id

        where c.cnic = %s
          and ip.paid_amount > 0
          and ip.paid_amount < ip.due_amount

        order by la.loan_id, ip.installment_id
    """

    return execute_query(
        query,
        [report_date, report_date, cnic]
    )