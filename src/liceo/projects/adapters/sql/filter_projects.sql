SELECT 
    p.*,
    COUNT(*) OVER () AS total_count
FROM liceo_projects p
WHERE p.name ilike :name
ORDER BY p.name
LIMIT :max
OFFSET :offset