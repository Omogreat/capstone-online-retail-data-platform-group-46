{{
    config(
        materialized='table'
    )
}}

SELECT
    -- Surrogate key
    MD5(customer_id::TEXT) AS customer_key,

    -- Natural key
    customer_id,

    -- Customer information
    first_name,
    last_name,

    CONCAT(first_name, ' ', last_name) AS full_name,

    email,
    phone,

    -- Customer account information
    signup_date,
    is_active,

    -- Audit timestamps
    created_at,
    updated_at

FROM {{ ref('stg_customers') }}