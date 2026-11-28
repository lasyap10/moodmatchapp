-- creating new table for cleaned data
CREATE OR REPLACE TABLE CLEAN_DATA AS
SELECT
    genres,
    overview,
    tagline,
    runtime,
    title
FROM
    read_csv_auto('data/movies_metadata.csv', ignore_errors=true)
WHERE
    overview IS NOT NULL AND
    runtime IS NOT NULL AND
    genres != '[]' AND
    runtime >= 60; 

-- updating the table by cleaning the genres column
UPDATE CLEAN_DATA
SET
    genres = REPLACE(REPLACE(REPLACE(REPLACE(REPLACE(REGEXP_REPLACE(genres, '''id'': \d+, ''name'': ', '', 'g'), '[', ''), '{', ''), '}', ''), ']', ''), '''', '');

-- deleting documentaries
DELETE FROM CLEAN_DATA
WHERE genres ILIKE '%Documentary%';

DELETE FROM CLEAN_DATA
WHERE genres ILIKE '%Foreign%';

-- removing foreign language overviews
DELETE FROM CLEAN_DATA
WHERE overview != REGEXP_REPLACE(overview, '[^\x00-\x7F]', '', 'g');

-- removing placeholder overviews
DELETE FROM CLEAN_DATA
WHERE overview ILIKE '%No overview found%'
   OR overview ILIKE '%Not Available%'
   OR TRIM(overview) = ''
   OR TRIM(overview) = 'x'
   OR overview ILIKE '%No overview.%'
   OR overview ILIKE '%No Overview%'
   OR overview ILIKE '...';

SELECT * FROM CLEAN_DATA LIMIT 10;

select count(title) as total_movies 
from 
    clean_data;

