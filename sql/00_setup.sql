CREATE OR REPLACE VIEW videos AS
SELECT * FROM 'C:/Gurleen/youtube-analysis/data/clean/videos_clean.parquet';

CREATE OR REPLACE VIEW channels AS
SELECT * FROM 'C:/Gurleen/youtube-analysis/data/clean/channels_clean.csv';

SELECT COUNT(*) FROM videos;   -- should show 25290