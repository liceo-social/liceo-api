INSERT INTO liceo_projects_cycles
(
    id,
    name,
    project_id,
    created_by,
    created_at,
    is_active
)
VALUES
(
    :id,
    :name,
    :project_id,
    :created_by,
    :created_at,
    :is_active
)
RETURNING id;