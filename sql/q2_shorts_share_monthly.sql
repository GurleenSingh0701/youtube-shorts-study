SELECT
    channel_handle,
    publish_month,
    SUM(
        CASE
            WHEN is_short_final THEN 1
            ELSE 0
        END
    ) AS shorts,
    COUNT(*) AS total_videos,
    ROUND(shorts / total_videos * 100.0, 1) AS shorts_pct
FROM
    videos
GROUP BY
    channel_handle,
    publish_month
ORDER BY
    channel_handle,
    publish_month