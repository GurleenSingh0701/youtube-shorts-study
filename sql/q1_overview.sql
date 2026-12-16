-- Q1: How many Shorts vs long videos does each channel have, and over what dates?
SELECT
    channel_handle,
    SUM(CASE WHEN is_short_final THEN 1 ELSE 0 END) AS shorts,
    COUNT(*)                                      AS total_videos,
    total_videos - shorts                         AS long_videos,
    ROUND(shorts / total_videos * 100.0, 1)       AS shorts_pct,
    MIN(published_at)                             AS first_upload,
    MAX(published_at)                             AS last_upload
FROM videos
GROUP BY channel_handle
ORDER BY shorts_pct DESC;