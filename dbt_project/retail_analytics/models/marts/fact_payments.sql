{{ config(
    materialized='table'
) }}

SELECT
    payment_id,
    order_id,
    payment_method,
    payment_status,
    amount,
    transaction_ref,
    paid_at,
    created_at,
    updated_at

FROM {{ ref('stg_payments') }}