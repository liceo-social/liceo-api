SELECT
    lp.id,
    lp.version,
    lp.name,
    lp.surname,
    lp.photo,
    lp.name || ' ' || lp.surname AS full_name,
    lp.alias,
    lp.birthdate,
    lp.active,
    EXTRACT(YEAR FROM AGE(current_date, lp.birthdate))::INTEGER as age,
    lp.sex,
    lp.genre,
    lp.responsible_id,
    lu.name || ' ' || lu.surname AS responsible_name,
    lp.created_at,
    lp.created_by,
    COUNT(*) OVER() as total_count
FROM liceo_people lp
LEFT JOIN liceo_users lu
ON lp.responsible_id = lu.id
JOIN liceo_projects_cycles_people lpcp
ON lpcp.person_id = lp.id
JOIN liceo_projects_cycles lpc
ON lpc.id = lpcp.cycle_id
JOIN liceo_projects lpr
ON lpc.project_id = lpr.id
WHERE 1 = 1
AND lp.name ilike :name
AND lp.surname ilike :surname
AND lp.alias ilike :alias
AND lp.sex=:sex
AND lp.genre=:genre
AND lp.active=:active
AND lp.birthdate <= :age_from
AND lp.birthdate >= :age_to
AND lp.responsible_id IN :responsible_ids
AND lpr.id IN :project_ids
ORDER BY lp.created_at DESC
LIMIT :max
OFFSET :offset;