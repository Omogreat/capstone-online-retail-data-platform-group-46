{{
    config(
        materialized='table'
    )
}}

SELECT
    -- Surrogate key
    MD5(product_id::TEXT) AS product_key,

    -- Natural key
    product_id,

    -- Category reference
    category_id,

    -- Product information
    UPPER(TRIM(sku)) AS sku,
    product_name,

    -- Pricing information
    unit_price,
    cost_price,

    -- Product status
    is_active,

    -- Audit timestamps
    created_at,
    updated_at

FROM {{ ref('stg_products') }}