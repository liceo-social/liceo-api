DELETE FROM liceo_projects_members 
WHERE project_id =:project_id
AND person_id IN :people_ids
RETURNING project_id, person_id;