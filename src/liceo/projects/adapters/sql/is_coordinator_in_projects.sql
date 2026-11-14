SELECT count(user_id) = :expected_count
FROM liceo_projects_coordinators 
WHERE user_id = :user_id
AND project_id IN :project_ids;