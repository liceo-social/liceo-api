INSERT INTO liceo_projects_cycles_users
(
    cycle_id,
    user_id,
    created_by,
    created_at
)
VALUES
(
    :cycle_id,
    :user_id,
    :created_by,
    :created_at
) 
ON CONFLICT(cycle_id, user_id)
DO NOTHING
RETURNING user_id;