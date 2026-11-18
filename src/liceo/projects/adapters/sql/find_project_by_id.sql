SELECT
    p.*,
    co_list AS coordinators
FROM liceo_projects p
LEFT JOIN LATERAL (
    SELECT json_agg(json_build_object(
        'user_id', c.user_id,
        'project_id', p.id,
        'created_by', c.created_by,
        'is_owner', c.is_owner
    )) AS co_list
    FROM liceo_projects_coordinators c
    WHERE c.project_id = p.id
) co ON true
WHERE p.id = :id;