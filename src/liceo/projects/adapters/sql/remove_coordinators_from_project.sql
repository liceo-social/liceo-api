DELETE FROM liceo_projects_coordinators 
WHERE project_id =:project_id
AND user_id IN :coordinator_ids
RETURNING project_id, user_id, is_owner;