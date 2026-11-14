SELECT 
    x.*,
   COUNT(*) OVER () AS total_count
FROM
(
SELECT
    lp.id,
    max(lp.version) as version,
    lp.name,
    lp.surname,
    lp.photo,
    lp.name || ' ' || lp.surname AS full_name,
    lp.alias,
    lp.birthdate,
    EXTRACT(YEAR FROM AGE(current_date, lp.birthdate))::INTEGER as age,
    lp.sex,
    lp.genre,
    lp.responsible_id,
    lu.name || ' ' || lu.surname AS responsible_name,
    lp.created_at,
    lp.created_by
FROM liceo_people lp
LEFT JOIN liceo_users lu
ON lp.responsible_id = lu.id
WHERE lp.name ilike :name
GROUP BY
    lp.id,
    lp.name,
    lp.surname,
    lp.photo,
    full_name,
    lp.alias,
    lp.birthdate,
    age,
    lp.sex,
    lp.genre,
    lp.responsible_id,
    responsible_name,
    lp.created_at,
    lp.created_by
) AS x 
ORDER BY x.created_at DESC
LIMIT :max
OFFSET :offset;