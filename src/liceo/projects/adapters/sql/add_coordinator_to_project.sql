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
) RETURNING (project_id, user_id);