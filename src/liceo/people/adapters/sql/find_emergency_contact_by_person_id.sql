SELECT 
    *
FROM liceo_people_contacts
WHERE person_id = :id 
AND is_emergency = 't';