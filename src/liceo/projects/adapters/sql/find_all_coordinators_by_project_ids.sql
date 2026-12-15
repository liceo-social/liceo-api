SELECT 
    lpc.*,
    COUNT(*) OVER () AS total_count
FROM liceo_projects_coordinators lpc
WHERE lpc.project_id IN :ids;