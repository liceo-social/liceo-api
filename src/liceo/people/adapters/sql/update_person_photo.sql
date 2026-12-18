UPDATE liceo_people lp
SET photo = :photo_id,
version =:version
WHERE lp.id = :person_id;