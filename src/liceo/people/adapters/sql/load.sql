SELECT
    lp.id,
    lp.version,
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
    lp.created_by,
    lp.created_at
FROM liceo_people lp
LEFT JOIN liceo_users lu
ON lp.responsible_id = lu.id
WHERE lp.id = :id