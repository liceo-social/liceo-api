UPDATE liceo_projects 
SET version = :version,
last_updated_at = :last_updated_at,
last_updated_by = :last_updated_by
WHERE id = :project_id;