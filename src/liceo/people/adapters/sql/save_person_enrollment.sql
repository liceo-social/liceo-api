INSERT INTO liceo_people_enrollments
(
    id,
    person_id,
    enrolled_at,
    enrolled_by
)
VALUES
(
    :id,
    :person_id,
    :enrolled_at,
    :enrolled_by
) RETURNING id;