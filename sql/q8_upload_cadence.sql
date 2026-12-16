-- Q8: Did channels post fewer long videos as they posted more Shorts?
SELECT
    channel_handle,
    YEAR(published_at) AS year,
    SUM(CASE WHEN is_short_final THEN 1 ELSE 0 END)     AS shorts,
    SUM(CASE WHEN NOT is_short_final THEN 1 ELSE 0 END) AS long_videos
FROM videos
WHERE YEAR(published_at) BETWEEN 2022 AND 2025
GROUP BY channel_handle, YEAR(published_at)
ORDER BY channel_handle, year;