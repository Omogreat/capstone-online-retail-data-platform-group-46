{{
    config(
        materialized='table'
    )
}}

WITH date_spine AS (

    SELECT
        generate_series(
            DATE '2026-01-28',
            DATE '2026-12-13',
            INTERVAL '1 day'
        )::DATE AS date_day

)

SELECT
    -- Date key in YYYYMMDD format
    TO_CHAR(date_day, 'YYYYMMDD')::INTEGER AS date_key,

    -- Actual calendar date
    date_day,

    -- Year information
    EXTRACT(YEAR FROM date_day)::INTEGER AS year,

    -- Quarter information
    EXTRACT(QUARTER FROM date_day)::INTEGER AS quarter,

    -- Month information
    EXTRACT(MONTH FROM date_day)::INTEGER AS month,
    TO_CHAR(date_day, 'Month') AS month_name,
    DATE_TRUNC('month', date_day)::DATE AS month_start_date,

    -- Day information
    EXTRACT(DAY FROM date_day)::INTEGER AS day,

    -- ISO weekday: Monday = 1, Sunday = 7
    EXTRACT(ISODOW FROM date_day)::INTEGER AS day_of_week,

    TO_CHAR(date_day, 'Day') AS day_name,

    -- Week information
    EXTRACT(WEEK FROM date_day)::INTEGER AS week_of_year,

    -- Weekend indicator
    CASE
        WHEN EXTRACT(ISODOW FROM date_day) IN (6, 7)
        THEN TRUE
        ELSE FALSE
    END AS is_weekend

FROM date_spine