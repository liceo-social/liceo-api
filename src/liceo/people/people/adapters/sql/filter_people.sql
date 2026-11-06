SELECT 
    x.*,
   COUNT(*) OVER () AS total_count
FROM
(
SELECT
    lu.id,
    max(lu.version) as version,
    lu.name,
    lu.surname,
    lu.photo,
    lu.name || ' ' || lu.surname AS full_name,
    lu.alias,
    lu.birthdate,
    lu.sex,    
    lu.genre,
    lu.responsible_id,
    lu.created_at
FROM liceo_people lu
WHERE lu.name ilike :name
GROUP BY
    lu.id,
    lu.name,
    lu.surname,
    lu.photo,
    lu.alias,
    lu.birthdate,
    lu.sex,    
    lu.genre,
    lu.responsible_id,
    lu.created_at
) AS x 
ORDER BY x.created_at DESC
LIMIT :max
OFFSET :offset;