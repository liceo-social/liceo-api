INSERT INTO liceo_projects_coordinators
(
    project_id,
    user_id,
    is_owner,
    created_by,
    created_at
)
VALUES
(
    :project_id,
    :user_id,
    :is_owner,
    :created_by,
    :created_at
) 
ON CONFLICT (project_id, user_id)
DO NOTHING
RETURNING project_id, user_id;