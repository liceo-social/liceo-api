INSERT INTO liceo_people_images
(
    person_id,
    storage_id,
    dimension,
    created_at,
    created_by
)
VALUES
(
    :person_id,
    :storage_id,
    :dimension,
    :created_at,
    :created_by
)
ON CONFLICT (person_id, dimension)
DO UPDATE SET
    storage_id=:storage_id,
    dimension=:dimension,
    last_updated_at=:last_updated_at,
    last_updated_by=:last_updated_by;