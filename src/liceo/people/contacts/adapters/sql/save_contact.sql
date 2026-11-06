INSERT INTO liceo_people_contacts
(
    id,
    version,
    type,
    value,
    relationship,
    notes,
    person_id,
    is_emergency,
    created_at,
    created_by
)
VALUES
(
    :id,
    :version,
    :type,
    :value,
    :relationship,
    :notes,
    :person_id,
    :is_emergency,
    :created_at,
    :created_by
) RETURNING id;