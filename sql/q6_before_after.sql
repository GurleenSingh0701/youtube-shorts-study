SELECT
    c.channel_handle,
    (
        CASE
            WHEN v.published_at < CAST(c.first_short_date AS TIMESTAMPTZ) THEN 'before'
            ELSE 'after'
        END
    ) AS period,
    COUNT(*) AS long_videos,
    ROUND(MEDIAN(v.views_per_day), 1) AS median_vpd
FROM
    videos AS v
    JOIN channels AS c ON v.channel_id = c.channel_id
WHERE
    NOT is_short_final
    AND NOT too_new
    AND c.is_starter
    AND v.published_at BETWEEN CAST(c.first_short_date AS TIMESTAMPTZ) - INTERVAL '6 months' AND CAST(c.first_short_date AS TIMESTAMPTZ) + INTERVAL '6 months'
GROUP BY
    c.channel_handle,
    CASE
        WHEN v.published_at < CAST(c.first_short_date AS TIMESTAMPTZ) THEN 'before'
        ELSE 'after'
    END
ORDER BY
    c.channel_handle,
    period