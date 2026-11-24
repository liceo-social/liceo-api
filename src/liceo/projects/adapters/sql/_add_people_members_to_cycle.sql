INSERT INTO liceo_projects_cycles_people
(
    cycle_id,
    person_id,
    created_by,
    created_at
)
VALUES
(
    :cycle_id,
    :person_id,
    :created_by,
    :created_at
) 
ON CONFLICT(cycle_id, person_id)
DO NOTHING
RETURNING person_id;