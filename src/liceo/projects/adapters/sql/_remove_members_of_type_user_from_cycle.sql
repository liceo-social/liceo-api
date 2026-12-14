DELETE FROM liceo_projects_cycles_users
WHERE cycle_id =:cycle_id
AND user_id IN :ids
RETURNING cycle_id, user_id;