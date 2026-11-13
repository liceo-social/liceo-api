UPDATE liceo_people
SET version=:version,
name=:name,
surname=:surname,
alias=:alias,
birthdate=:birthdate,
sex=:sex,
genre=:genre,
responsible_id=:responsible_id,
last_updated_at=:last_updated_at,
last_updated_by=:last_updated_by
WHERE id=:id
RETURNING id;