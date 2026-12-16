SELECT
    c.shorts_group,
    COUNT(DISTINCT c.channel_id) as channels,
    COUNT(*) AS long_videos,
    ROUND(MEDIAN(v.views_per_day_per_1k_subs), 3) as median_vpd_per_1k_subs
FROM
    videos AS v
    JOIN channels AS c ON v.channel_id = c.channel_id
WHERE
    NOT is_short_final
    AND NOT too_new
    AND in_main_window
    AND active_2026
GROUP BY
    c.shorts_group,
ORDER BY c.shorts_group