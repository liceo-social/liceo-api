SELECT count(id) = :expected_count
FROM liceo_projects_coordinators 
WHERE user_id = :user_id
AND project_id in :project_ids;