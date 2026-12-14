SELECT
    p.*,
    co_list AS coordinators,
    cy_list AS cycles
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
LEFT JOIN LATERAL (
    SELECT json_agg(json_build_object(
        'id', c.id,
        'name', c.name,
        'is_active', c.is_active,
        'active_since', c.active_since,
        'active_until', c.active_until,
        'project_id', p.id,
        'created_at', c.created_at,
        'created_by', c.created_by
    )) AS cy_list
    FROM liceo_projects_cycles c
    WHERE c.project_id = p.id
) cy ON true
WHERE p.id = :id;