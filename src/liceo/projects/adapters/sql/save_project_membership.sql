INSERT INTO liceo_projects_members
(
    id,
    version,
    project_id,
    person_id,
    created_by,
    created_at
)
VALUES
(
    :id,
    :version,
    :project_id,
    :person_id,
    :created_by,
    :created_at
) RETURNING id;