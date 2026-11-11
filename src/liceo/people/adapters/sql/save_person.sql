INSERT INTO liceo_people
(
    id,
    version,
    name,
    surname,
    alias,
    birthdate,
    sex,
    genre,
    responsible_id,
    created_at,
    created_by
)
VALUES
(
    :id,
    :version,
    :name,
    :surname,
    :alias,
    :birthdate,
    :sex,
    :genre,
    :responsible_id,
    :created_at,
    :created_by
) RETURNING id;