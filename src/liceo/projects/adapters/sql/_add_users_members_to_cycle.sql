INSERT INTO liceo_projects_cycles_users
(
    project_id,
    cycle_id,
    user_id,
    created_by,
    created_at
)
VALUES
(
    :project_id,
    :cycle_id,
    :user_id,
    :created_by,
    :created_at
) 
ON CONFLICT(project_id, cycle_id, user_id)
DO NOTHING
RETURNING project_id, user_id;