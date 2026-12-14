DELETE FROM liceo_projects_cycles_people
WHERE cycle_id =:cycle_id
AND person_id IN :ids
RETURNING cycle_id, person_id;