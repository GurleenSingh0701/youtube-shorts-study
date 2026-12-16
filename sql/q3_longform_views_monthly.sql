SELECT
    channel_handle,
    publish_month,
    COUNT(*) AS long_videos,
    ROUND(MEDIAN(views_per_day), 1) AS median_long_vpd
FROM
    videos
WHERE
    NOT is_short_final
    AND NOT too_new
    AND in_main_window
GROUP BY
    channel_handle,
    publish_month
ORDER BY
    channel_handle,
    publish_month