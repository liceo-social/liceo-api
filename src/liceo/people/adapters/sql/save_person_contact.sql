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
) 
ON CONFLICT (id) DO UPDATE SET
    name=EXCLUDED.name,  
    type=EXCLUDED.type,
    value=EXCLUDED.value,
    relationship=EXCLUDED.relationship,
    notes=EXCLUDED.notes,
    is_emergency=EXCLUDED.is_emergency
RETURNING id;