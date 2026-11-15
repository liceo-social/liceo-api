SELECT 
ph.id,
ph.path,
ph.filetype
FROM liceo_people_files ph
JOIN liceo_people lp
ON ph.id = lp.photo
AND ph.person_id = lp.id
WHERE ph.person_id=:person_id