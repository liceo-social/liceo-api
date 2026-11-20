INSERT INTO liceo_projects_cycles
(
    id,
    name,
    project_id,
    created_by,
    created_at
)
VALUES
(
    :id,
    :name,
    :project_id,
    :created_by,
    :created_at
)
RETURNING id;