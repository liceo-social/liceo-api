SELECT 
    DISTINCT(lpc.project_id) as ids
FROM liceo_projects_cycles_people lpcp 
JOIN liceo_projects_cycles lpc 
ON lpcp.cycle_id = lpc.id 
WHERE person_id = :id;
