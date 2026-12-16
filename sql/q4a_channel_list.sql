-- Q4a: Which active channels are high / medium / low Shorts?
SELECT
    channel_handle,
    size_group,
    shorts_share_2025_26,
    shorts_group
FROM channels
WHERE active_2026
ORDER BY shorts_share_2025_26 DESC;