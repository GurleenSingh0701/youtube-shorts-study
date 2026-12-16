-- P5: The 100 long videos used for hand-labelling.
-- Ordered by a hash of the video ID, so anyone re-running this gets the same 100 (any DuckDB version).
SELECT
    video_id,
    channel_handle,
    title,
    description_300
FROM
    videos
WHERE
    NOT is_short_final
    AND in_main_window
ORDER BY
    md5(video_id || 'seed42')
LIMIT
    100;