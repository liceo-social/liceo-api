INSERT INTO liceo_projects_members
(
    project_id,
    person_id,
    created_by,
    created_at
)
VALUES
(
    :project_id,
    :person_id,
    :created_by,
    :created_at
) RETURNING (project_id, person_id);