WITH payment_metrics AS (
    SELECT
        payment_method,

        COUNT(*) AS total_payments,

        COUNT(*) FILTER (
            WHERE payment_status = 'successful'
        ) AS successful_payments,

        COUNT(*) FILTER (
            WHERE payment_status = 'failed'
        ) AS failed_payments,

        COUNT(*) FILTER (
            WHERE payment_status = 'pending'
        ) AS pending_payments,

        COUNT(*) FILTER (
            WHERE payment_status = 'refunded'
        ) AS refunded_payments,

        SUM(amount) AS total_payment_amount,

        SUM(amount) FILTER (
            WHERE payment_status = 'successful'
        ) AS successful_payment_amount

    FROM analytics_staging.stg_payments
    GROUP BY payment_method
)

SELECT
    payment_method,
    total_payments,
    successful_payments,
    failed_payments,
    pending_payments,
    refunded_payments,

    ROUND(
        successful_payments * 100.0
        / NULLIF(total_payments, 0),
        2
    ) AS success_rate_percentage,

    total_payment_amount,
    successful_payment_amount

FROM payment_metrics
ORDER BY success_rate_percentage DESC;