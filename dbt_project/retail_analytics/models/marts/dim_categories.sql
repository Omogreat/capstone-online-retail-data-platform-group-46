{{
    config(
        materialized='table'
    )
}}

SELECT
    -- Surrogate key
    MD5(category_id::TEXT) AS category_key,

    -- Natural key
    category_id,

    -- Category information
    INITCAP(TRIM(category_name)) AS category_name,

    NULLIF(TRIM(description), '') AS description,

    -- Audit timestamps
    created_at,
    updated_at

FROM {{ ref('stg_categories') }}