INSERT INTO liceo_people_contacts
(
    id,
    name,  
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
    :name,
    :type,
    :value,
    :relationship,
    :notes,
    :person_id,
    :is_emergency,
    :created_at,
    :created_by
) RETURNING id;