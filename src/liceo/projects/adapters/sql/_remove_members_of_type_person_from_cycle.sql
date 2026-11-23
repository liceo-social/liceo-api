DELETE FROM liceo_projects_cycles_people
WHERE project_id =:project_id
AND cycle_id =:cycle_id
AND person_id IN :ids
RETURNING project_id, cycle_id, person_id;