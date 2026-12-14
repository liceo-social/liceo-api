SELECT 
  * 
FROM liceo_people_enrollments
WHERE person_id = :id
ORDER BY enrolled_at DESC LIMIT 1;