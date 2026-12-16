SELECT
    is_short_final,
    CASE
        WHEN published_at < '2025-03-31' THEN 'old view count'
        ELSE 'new view count'
    END AS view_rule,
    COUNT(*) AS number_of_videos,
    ROUND(MEDIAN(engagement_rate) * 100, 2) AS median_engagement_rate
FROM
    videos
WHERE
    NOT too_new
GROUP BY
    is_short_final,
    view_rule,