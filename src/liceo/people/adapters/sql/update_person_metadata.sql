UPDATE liceo_people
SET version=:version,
last_updated_at=:last_updated_at,
last_updated_by=:last_updated_by
WHERE id=:id;