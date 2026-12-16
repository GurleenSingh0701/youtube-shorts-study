SELECT
    channel_handle,
    publish_month,
    COUNT(*) AS total_videos,
    SUM(
        CASE
            WHEN is_short_final THEN 1
            ELSE 0
        END
    ) AS shorts,
    ROUND(shorts / total_videos * 100.0, 1) AS shorts_pct,
    COUNT(*) FILTER(
        WHERE
            NOT is_short_final
    ) AS long_videos,
    ROUND(
        MEDIAN(views_per_day) FILTER(
            WHERE
                NOT is_short_final
        ),
        1
    ) AS median_long_vpd
FROM
    videos
WHERE
    in_main_window
GROUP BY
    channel_handle,
    publish_month
HAVING
    COUNT(*) FILTER(
        WHERE
            NOT is_short_final
    ) >= 2
ORDER BY
    channel_handle,
    publish_month