-- Q4b: How many active channels are in each Shorts group x size group?
SELECT
    shorts_group,
    size_group,
    COUNT(*) AS channels
FROM channels
WHERE active_2026
GROUP BY shorts_group, size_group
ORDER BY shorts_group, size_group;