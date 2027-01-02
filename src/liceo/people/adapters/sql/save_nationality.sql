INSERT INTO liceo_people_nationalities
(
    id,
    person_id,
    country_code,
    country_name,
    type,
    starts_at,
    ends_at,
    created_by,
    created_at,
    last_updated_at,
    last_updated_by
)
VALUES
(
    :id,
    :person_id,
    :country_code,
    :country_name,
    :type,
    :starts_at,
    :ends_at,
    :created_by,
    :created_at,
    :last_updated_at,
    :last_updated_by
)
ON CONFLICT (id) DO UPDATE SET
    country_code=EXCLUDED.country_code,
    country_name=EXCLUDED.country_name,
    type=EXCLUDED.type,
    starts_at=EXCLUDED.starts_at,
    ends_at=EXCLUDED.ends_at,
    last_updated_at=EXCLUDED.last_updated_at,
    last_updated_by=EXCLUDED.last_updated_by
RETURNING id;