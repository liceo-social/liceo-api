SELECT
 *
FROM liceo_people_contacts
WHERE person_id=:person_id
ORDER BY created_at DESC;