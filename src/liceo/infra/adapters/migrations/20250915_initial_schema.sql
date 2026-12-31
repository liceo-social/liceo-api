-- ########################
-- ###        ADMIN     ###
-- ########################

CREATE TABLE IF NOT EXISTS liceo_users (
    id TEXT PRIMARY KEY,
    version INTEGER NOT NULL,
    name TEXT,
    surname TEXT,
    username TEXT,
    password TEXT,
    password_expired BOOLEAN DEFAULT FALSE,
    account_active BOOLEAN DEFAULT FALSE,
    account_blocked BOOLEAN DEFAULT FALSE,
    account_expired BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL,
    created_by TEXT NOT NULL,
    last_updated_at TIMESTAMP,
    last_updated_by TEXT,
    UNIQUE("username")
);

-- ONE TIME TOKENS:
-- - token should be stored as a hash (token_hash)
-- - only one ott can exist at any given point in time for a given user (UNIQUE(user_id))
-- - it can't be used more than once (used_at)
-- - it can be used until expired unless already used (expires_at)
-- - it should point to a valid user (FK)
CREATE TABLE IF NOT EXISTS liceo_users_ott (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    token_hash TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    used_at TIMESTAMP,
    UNIQUE("user_id"),
    CONSTRAINT fk_liceo_users_ott_user_id FOREIGN KEY (user_id) REFERENCES liceo_users(id)
);

CREATE TABLE IF NOT EXISTS liceo_permissions (
    id TEXT PRIMARY KEY,
    name TEXT,
    description TEXT
);

CREATE TABLE IF NOT EXISTS liceo_roles (
    id TEXT PRIMARY KEY,
    version INTEGER NOT NULL,
    name TEXT,
    description TEXT,
    created_at TIMESTAMP NOT NULL,
    created_by TEXT NOT NULL,
    last_updated_at TIMESTAMP,
    last_updated_by TEXT,
    CONSTRAINT fk_roles_created_by FOREIGN KEY (created_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_roles_last_updated_by FOREIGN KEY (last_updated_by) REFERENCES liceo_users(id)
);

CREATE TABLE IF NOT EXISTS liceo_roles_permissions (
    role_id TEXT,
    permission_id TEXT,
    UNIQUE("role_id", "permission_id"),
    CONSTRAINT fk_roles_permissions_roles FOREIGN KEY (role_id) REFERENCES liceo_roles(id),
    CONSTRAINT fk_roles_permissions_permissions FOREIGN KEY (permission_id) REFERENCES liceo_permissions(id)
);

CREATE TABLE IF NOT EXISTS liceo_roles_users (
    role_id TEXT,
    user_id TEXT,
    UNIQUE("role_id", "user_id"),
    CONSTRAINT fk_roles_users_roles FOREIGN KEY (role_id) REFERENCES liceo_roles(id),
    CONSTRAINT fk_roles_users_users FOREIGN KEY (user_id) REFERENCES liceo_users(id)
);


-- ########################
-- ###      FILES       ###
-- ########################

CREATE TABLE IF NOT EXISTS liceo_storage (
    id TEXT PRIMARY KEY,
    version INTEGER NOT NULL,
    filename TEXT,
    type TEXT,
    path TEXT,
    created_at TIMESTAMP NOT NULL,
    created_by TEXT NOT NULL,
    CONSTRAINT fk_storage_created_by FOREIGN KEY (created_by) REFERENCES liceo_users(id)
);

CREATE TABLE IF NOT EXISTS liceo_users_images (
    user_id TEXT,
    storage_id TEXT,
    dimension TEXT DEFAULT 'original', -- small, medium, large, original
    created_at TIMESTAMP NOT NULL,
    created_by TEXT NOT NULL,
    last_updated_at TIMESTAMP,
    last_updated_by TEXT,
    UNIQUE("user_id", "dimension"),
    CONSTRAINT fk_users_images_created_by FOREIGN KEY (created_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_users_images_last_updated_by FOREIGN KEY (last_updated_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_users_images_users FOREIGN KEY (user_id) REFERENCES liceo_users(id),
    CONSTRAINT fk_users_images_storage FOREIGN KEY (storage_id) REFERENCES liceo_storage(id)
);

-- ########################
-- ###      MAILS       ###
-- ########################

CREATE TABLE liceo_mails (
    id TEXT PRIMARY KEY,
    version INTEGER NOT NULL,
    recipient TEXT NOT NULL,
    subject TEXT NOT NULL,
    body TEXT NOT NULL,
    status TEXT NOT NULL, -- PENDING, SENT, FAILED
    retry_count INT NOT NULL DEFAULT 0,
    max_retries INT NOT NULL DEFAULT 5,
    next_attempt_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    last_error TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_by TEXT,
    sent_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT fk_outbound_emails_created_by FOREIGN KEY (created_by) REFERENCES liceo_users(id)
);

CREATE INDEX idx_liceo_mails_status_next_attempt
ON liceo_mails (status, next_attempt_at);

-- ########################
-- ###     EVENTS       ###
-- ########################

CREATE TABLE IF NOT EXISTS liceo_events (
    id TEXT PRIMARY KEY,
    version INTEGER NOT NULL,
    aggregate_id TEXT,
    aggregate_type TEXT,
    event_type TEXT,
    event_at TIMESTAMP,
    event_by TEXT,
    data JSONB,
    UNIQUE("aggregate_id", "aggregate_type", "version"),
    CONSTRAINT fk_liceo_events_event_by FOREIGN KEY (event_by) REFERENCES liceo_users(id)
);

-- ########################
-- ###     PEOPLE       ###
-- ########################

CREATE TABLE IF NOT EXISTS liceo_people (
    id TEXT PRIMARY KEY,
    version INTEGER NOT NULL,
    name TEXT,
    surname TEXT,
    photo TEXT,
    alias TEXT,
    active BOOLEAN DEFAULT TRUE,
    birthdate TIMESTAMP,
    sex TEXT,
    genre TEXT,
    responsible_id TEXT,
    created_at TIMESTAMP NOT NULL,
    created_by TEXT NOT NULL,
    last_updated_at TIMESTAMP,
    last_updated_by TEXT,
    CONSTRAINT fk_people_responsible FOREIGN KEY (responsible_id) REFERENCES liceo_users(id),
    CONSTRAINT fk_people_created_by FOREIGN KEY (created_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_people_last_updated_by FOREIGN KEY (last_updated_by) REFERENCES liceo_users(id)
);

CREATE TABLE IF NOT EXISTS liceo_people_contacts (
    id TEXT PRIMARY KEY,
    name TEXT,
    type TEXT NOT NULL,
    value TEXT NOT NULL,
    relationship TEXT NOT NULL,
    notes TEXT,
    person_id TEXT,
    is_emergency BOOLEAN,
    created_at TIMESTAMP NOT NULL,
    created_by TEXT NOT NULL,
    last_updated_at TIMESTAMP,
    last_updated_by TEXT,
    CONSTRAINT fk_contacts_person FOREIGN KEY (person_id) REFERENCES liceo_people(id),
    CONSTRAINT fk_contacts_created_by FOREIGN KEY (created_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_contacts_last_updated_by FOREIGN KEY (last_updated_by) REFERENCES liceo_users(id)
);

CREATE TABLE IF NOT EXISTS liceo_people_identifications (
    id TEXT PRIMARY KEY,
    type TEXT,
    value TEXT,
    expiration_date TIMESTAMP,
    person_id TEXT,
    created_at TIMESTAMP NOT NULL,
    created_by TEXT NOT NULL,
    last_updated_at TIMESTAMP,
    last_updated_by TEXT,
    CONSTRAINT fk_identifications_person FOREIGN KEY (person_id) REFERENCES liceo_people(id),
    CONSTRAINT fk_identifications_created_by FOREIGN KEY (created_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_identifications_last_updated_by FOREIGN KEY (last_updated_by) REFERENCES liceo_users(id)
);

CREATE TABLE IF NOT EXISTS liceo_people_files (
    id TEXT PRIMARY KEY,
    person_id TEXT,
    filename TEXT,
    filetype TEXT,
    path TEXT,    
    created_at TIMESTAMP NOT NULL,
    created_by TEXT NOT NULL,
    last_updated_at TIMESTAMP,
    last_updated_by TEXT,
    CONSTRAINT fk_users_images_created_by FOREIGN KEY (created_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_users_images_last_updated_by FOREIGN KEY (last_updated_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_users_storage_person FOREIGN KEY (person_id) REFERENCES liceo_people(id)
);

CREATE TABLE IF NOT EXISTS liceo_people_enrollments (
    id TEXT PRIMARY KEY,
    person_id TEXT NOT NULL,
    enrolled_at TIMESTAMP NOT NULL,
    enrolled_by TEXT NOT NULL,
    disenrolled_at TIMESTAMP,
    disenrolled_by TEXT,
    disenrolled_approved_by TEXT,
    disenrolled_code TEXT,
    disenrolled_notes TEXT,
    CONSTRAINT fk_enrollments_person FOREIGN KEY (person_id) REFERENCES liceo_people(id),
    CONSTRAINT fk_enrollments_enrolled_by FOREIGN KEY (enrolled_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_enrollments_disenrolled_by FOREIGN KEY (disenrolled_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_enrollments_disenrolled_approved_by FOREIGN KEY (disenrolled_approved_by) REFERENCES liceo_users(id)
);


CREATE TABLE IF NOT EXISTS liceo_people_nationalities (
    id TEXT PRIMARY KEY,
    person_id TEXT NOT NULL,
    country_code VARCHAR(3) NOT NULL,
    country_name TEXT,
    type TEXT,
    starts_at DATE NOT NULL,
    ends_at DATE NOT NULL,
    created_by TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL,
    last_updated_at TIMESTAMP,
    last_updated_by TEXT NOT,
    UNIQUE(person_id, nationality_code, start_date)
    CONSTRAINT fk_nationalities_person FOREIGN KEY (person_id) REFERENCES liceo_people(id),
    CONSTRAINT fk_nationalities_created_by FOREIGN KEY (created_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_nationalities_last_updated_by FOREIGN KEY (last_updated_by) REFERENCES liceo_users(id)
);

-- ########################
-- ###     PROJECTS     ###
-- ########################

CREATE TABLE IF NOT EXISTS liceo_projects (
    id TEXT PRIMARY KEY,
    version INTEGER NOT NULL,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL,
    created_by TEXT NOT NULL,
    last_updated_at TIMESTAMP,
    last_updated_by TEXT,
    UNIQUE("name"),
    CONSTRAINT fk_projects_created_by FOREIGN KEY (created_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_projects_last_updated_by FOREIGN KEY (last_updated_by) REFERENCES liceo_users(id)
);

CREATE TABLE IF NOT EXISTS liceo_projects_coordinators (
    project_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    is_owner BOOLEAN,
    created_at TIMESTAMP NOT NULL,
    created_by TEXT NOT NULL,
    last_updated_at TIMESTAMP,
    last_updated_by TEXT,
    UNIQUE("project_id", "user_id"),
    CONSTRAINT fk_projects_coordinators_project_id FOREIGN KEY (project_id) REFERENCES liceo_projects(id),
    CONSTRAINT fk_projects_coordinators_user_id FOREIGN KEY (user_id) REFERENCES liceo_users(id),
    CONSTRAINT fk_projects_coordinators_created_by FOREIGN KEY (created_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_projects_coordinators_last_updated_by FOREIGN KEY (last_updated_by) REFERENCES liceo_users(id)
);


CREATE TABLE IF NOT EXISTS liceo_projects_cycles (
    id TEXT PRIMARY KEY,
    project_id TEXT,
    name TEXT,
    active_since TIMESTAMP,
    active_until TIMESTAMP,
    is_active BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP,
    created_by TEXT,
    last_updated_at TIMESTAMP,
    last_updated_by TEXT,
    CONSTRAINT fk_projects_cycles_project_id FOREIGN KEY (project_id) REFERENCES liceo_projects(id),
    CONSTRAINT fk_projects_cycles_created_by FOREIGN KEY (created_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_projects_cycles_last_updated_by FOREIGN KEY (last_updated_by) REFERENCES liceo_users(id)
);

CREATE TABLE IF NOT EXISTS liceo_projects_cycles_people (                           
    person_id TEXT NOT NULL,
    cycle_id TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL,
    created_by TEXT NOT NULL,
    last_updated_at TIMESTAMP,
    last_updated_by TEXT,
    UNIQUE("cycle_id", "person_id"),
    CONSTRAINT fk_projects_cycles_people_cycle_id FOREIGN KEY (cycle_id) REFERENCES liceo_projects_cycles(id),
    CONSTRAINT fk_projects_cycles_people_person_id FOREIGN KEY (person_id) REFERENCES liceo_people(id),
    CONSTRAINT fk_projects_cycles_people_created_by FOREIGN KEY (created_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_projects_cycles_people_last_updated_by FOREIGN KEY (last_updated_by) REFERENCES liceo_users(id)
);

CREATE TABLE IF NOT EXISTS liceo_projects_cycles_users (
    user_id TEXT NOT NULL,
    cycle_id TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL,
    created_by TEXT NOT NULL,
    last_updated_at TIMESTAMP,
    last_updated_by TEXT,
    UNIQUE("cycle_id", "user_id"),
    CONSTRAINT fk_projects_cycles_users_cycle_id FOREIGN KEY (cycle_id) REFERENCES liceo_projects_cycles(id),
    CONSTRAINT fk_projects_cycles_users_user_id FOREIGN KEY (user_id) REFERENCES liceo_users(id),
    CONSTRAINT fk_projects_cycles_users_created_by FOREIGN KEY (created_by) REFERENCES liceo_users(id),
    CONSTRAINT fk_projects_cycles_users_last_updated_by FOREIGN KEY (last_updated_by) REFERENCES liceo_users(id)
);

CREATE UNIQUE INDEX liceo_projects_coordinators_only_one_owner ON liceo_projects_coordinators (is_owner, project_id) WHERE is_owner = TRUE;