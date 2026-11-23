DELETE FROM liceo_projects_cycles_users
WHERE project_id =:project_id
AND cycle_id =:cycle_id
AND user_id IN :ids
RETURNING project_id, cycle_id, user_id;