-- #######################
-- ###      USERS      ###
-- #######################

-- DEFAULT ADMIN USER (john.doe@liceo.social/superpassword)
INSERT INTO liceo_users (
    id,
    version,
    name,
    surname,
    username,
    password,
    password_expired,
    account_active,
    account_blocked,
    account_expired,
    created_at,
    created_by
)
VALUES 
(
    'ZLP35KRt4jm8EkaebeWjJP', 
    1,
    'John', 
    'Doe', 
    'john.doe@liceo.social', 
    '$2b$10$Yxoh.mrE75jD1U.U7dBYV.pPLkgh1pwpUKPXavugoFLuujp98Radu', 
    FALSE,
    TRUE,
    FALSE,
    FALSE,
    '2026-02-06T16:59:35.444164', 
    'ZLP35KRt4jm8EkaebeWjJP'
);

INSERT INTO liceo_users 
(
    id,
    version,
    name,
    surname,
    username,
    password,
    password_expired,
    account_active,
    account_blocked,
    account_expired,
    created_at,
    created_by
)
VALUES 
(
    'UAF65EbeDYf7X8CfjZfoqM', 
    1,
    'Pedro', 
    'Gutierrez', 
    'pedro.gutierrez@liceo.social', 
    '$2b$10$Yxoh.mrE75jD1U.U7dBYV.pPLkgh1pwpUKPXavugoFLuujp98Radu', 
    FALSE,
    TRUE,
    FALSE,
    FALSE,
    '2026-02-06T16:59:35.444164', 
    'ZLP35KRt4jm8EkaebeWjJP'
);

-- #######################
-- ###   PERMISSIONS   ###
-- #######################

-- USERS
INSERT INTO liceo_permissions (id, name, description) VALUES ('kKCRCZrgu6f7LmQeKeBpn4', 'USERS_LIST', 'allows listing users');
INSERT INTO liceo_permissions (id, name, description) VALUES ('wZwcsF4frKkXEDQNiT2vyi', 'USERS_SHOW', 'shows a specific user');
INSERT INTO liceo_permissions (id, name, description) VALUES ('BFtJeZG2AprxV4EQThYjzD', 'USERS_CREATE', 'allows creating a new user');
INSERT INTO liceo_permissions (id, name, description) VALUES ('NPFxsWHzDUdsYqsJReC9k8', 'USERS_UPDATE_DETAILS', 'allows updating user details');
INSERT INTO liceo_permissions (id, name, description) VALUES ('tKEqg6EMhAFb6og8VJuz7B', 'USERS_UPDATE_PASSWORD', 'allows updating user password');
INSERT INTO liceo_permissions (id, name, description) VALUES ('zrijiR9osDidEX6dQFp5hV', 'USERS_UPDATE_SECURITY', 'allows updating user security properties');
INSERT INTO liceo_permissions (id, name, description) VALUES ('E5UHdKppeafy3WLn7XBpnr', 'USERS_PROFILE', 'allows users to check their profile info');

-- ROLES
INSERT INTO liceo_permissions (id, name, description) VALUES ('J9fYxw932HbnRs5RzaYbbs', 'ROLES_LIST', 'allows listing roles');
INSERT INTO liceo_permissions (id, name, description) VALUES ('JLEBxFv8WmocNkmmZyeyxT', 'ROLES_CREATE', 'allows creating a new role');
INSERT INTO liceo_permissions (id, name, description) VALUES ('F7QiKhsph82Pq7mpKKXcKH', 'ROLES_SHOW', 'allows showing details from a role');
INSERT INTO liceo_permissions (id, name, description) VALUES ('FUw9KNMVzPaQ7zh8ibJNTc', 'ROLES_UPDATE', 'allows to update a role');
INSERT INTO liceo_permissions (id, name, description) VALUES ('9vXZSdQeimR7oB3rRa4Lba', 'ROLES_DELETE', 'allows to update a role');

-- PERMISSIONS
INSERT INTO liceo_permissions (id, name, description) VALUES ('aNqYks4FyWdmNGSdvUKwfD', 'PERMISSIONS_LIST', 'allows to list permissions');

-- STORAGE
INSERT INTO liceo_permissions (id, name, description) VALUES ('8abQNKu4jXMrQPyrteBXcD', 'STORAGE_UPLOAD', 'allows to upload files');
INSERT INTO liceo_permissions (id, name, description) VALUES ('Fi9rbWdjGrcpLttbkLRHpL', 'STORAGE_DOWNLOAD', 'allows to download files');

-- PEOPLE
INSERT INTO liceo_permissions (id, name, description) VALUES ('33Eccx9gpXqbE9mCBi5596', 'PEOPLE_CREATE', 'allows to create people');
INSERT INTO liceo_permissions (id, name, description) VALUES ('oR3CgrDBrYSbCr3gb4VN9H', 'PEOPLE_LIST', 'allows to list people');
INSERT INTO liceo_permissions (id, name, description) VALUES ('hWuU6mFGoARwrXqDyJLYmu', 'PEOPLE_PHOTO_DOWNLOAD', 'allows to download person profile photo');
INSERT INTO liceo_permissions (id, name, description) VALUES ('RbSBSjYGonyzSZsutsdK8d', 'PEOPLE_UPDATE_BASIC_DETAILS', 'allows to update person basic details');
INSERT INTO liceo_permissions (id, name, description) VALUES ('FxHh98UhkgCH7PGppQMuEE', 'PEOPLE_LOAD_BASIC_DETAILS', 'allows to update person basic details');
INSERT INTO liceo_permissions (id, name, description) VALUES ('QLuTmSyjLkGShH4Br2Csu7', 'PEOPLE_CONTACTS', 'allows to get a person contacts');
INSERT INTO liceo_permissions (id, name, description) VALUES ('5w4jSaVux5PHB6KCADfEcn', 'PEOPLE_CONTACTS_ADD', 'allows to add a contact to a person');
INSERT INTO liceo_permissions (id, name, description) VALUES ('oU6UzHMW7vQmH5XD4XwDAV', 'PEOPLE_CONTACTS_UPDATE', 'allows to update a person contact');
INSERT INTO liceo_permissions (id, name, description) VALUES ('7kjX5vbdA9LV8z3Vwfp5fd', 'PEOPLE_CONTACTS_DELETE', 'allows to delete a contact from a person');
INSERT INTO liceo_permissions (id, name, description) VALUES ('Tmk8D9qtYZRzecjpdokRvx', 'PEOPLE_CONTACTS_SHOW', 'allows to show a contact from a person');
INSERT INTO liceo_permissions (id, name, description) VALUES ('kzGmaq2ZLZ7REk7EPqDEht', 'PEOPLE_CONTACTS_CHANGE_EMERGENCY', 'allows to change a person emergency contact');
INSERT INTO liceo_permissions (id, name, description) VALUES ('fsgshRv5gQpPy5EyqMz47J', 'PEOPLE_NATIONALITIES', 'allows to get a person nationalities');
INSERT INTO liceo_permissions (id, name, description) VALUES ('Jv9Y4RuCxv9MDx9XQp4EWo', 'PEOPLE_NATIONALITIES_ADD', 'allows to add a person nationality');
INSERT INTO liceo_permissions (id, name, description) VALUES ('UhKsoKomYaF84hq6EyBwWo', 'PEOPLE_NATIONALITIES_UPDATE', 'allows to update a person nationality');
INSERT INTO liceo_permissions (id, name, description) VALUES ('9TkPc7AKVyc27bKUnni3Wm', 'PEOPLE_NATIONALITIES_DELETE', 'allows to delete a nationality from a person');
INSERT INTO liceo_permissions (id, name, description) VALUES ('TGFnW4G8Z2aRwb962TGGKu', 'PEOPLE_NATIONALITIES_SHOW', 'allows to show a nationality from a person');



-- PROJECTS
INSERT INTO liceo_permissions (id, name, description) VALUES ('mgewHChKbk5rAbbc5fAnQU', 'PROJECTS_CREATE', 'allows to create projects');
INSERT INTO liceo_permissions (id, name, description) VALUES ('LGoiyMGdNGPFXhzVP7MXnf', 'PROJECTS_LIST', 'allows to list or filter projects');
INSERT INTO liceo_permissions (id, name, description) VALUES ('KrMBkC2Qg5aBFo2GoTMe7z', 'PROJECTS_ADD_MEMBERSHIP', 'allows to add a person to the project');
INSERT INTO liceo_permissions (id, name, description) VALUES ('8fvxbEm9GZ96gAmF67EExy', 'PROJECTS_ADD_COORDINATOR', 'allows to add a coordinator to the project');
INSERT INTO liceo_permissions (id, name, description) VALUES ('JEaWqpg6guams3awBJ2QTb', 'PROJECTS_QUERY_COORDINATORS_BY_PROJECTS', 'allows to find coordinators in the projects passed');
INSERT INTO liceo_permissions (id, name, description) VALUES ('B7PK6uemcSQC55EpAxE6rm', 'PROJECTS_REMOVE_MEMBERSHIP', 'allows to remove members from projects');
INSERT INTO liceo_permissions (id, name, description) VALUES ('gJkuitqMPw9wEnjgsNpLWA', 'PROJECTS_REMOVE_COORDINATOR', 'allows to remove coordinators from projects');


-- MASTER DATA
INSERT INTO liceo_permissions (id, name, description) VALUES ('9EBZsdngdyPwqSJdNgPSrY', 'MASTER_DATA_READ', 'allows to read master data');

-- #######################
-- ###      ROLES      ###
-- #######################

-- USERS
INSERT INTO liceo_roles 
(
    id, 
    version, 
    name, 
    description,
    created_at,
    created_by
) 
VALUES 
(
    'RZ2JLgj89aFmyjv6yngmJ7', 
    1, 
    'ROLE_USER', 
    'default permission for regular users',
    '2026-02-06T16:59:35.444164', 
    'ZLP35KRt4jm8EkaebeWjJP'
);

-- ADMINS
INSERT INTO liceo_roles 
(
    id, 
    version, 
    name, 
    description,
    created_at,
    created_by
) 
VALUES 
(
    'rDCJKyPVeGLfmboVS7PkXC', 
    1, 
    'ROLE_ADMIN', 
    'allows any action in the system',
    '2026-02-06T16:59:35.444164', 
    'ZLP35KRt4jm8EkaebeWjJP'
);

-- #######################
-- #  ROLES_PERMISSIONS  #
-- #######################

-- ADMIN/USERS_LIST
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'kKCRCZrgu6f7LmQeKeBpn4');
-- ADMIN/USERS_SHOW
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'wZwcsF4frKkXEDQNiT2vyi');
-- ADMIN/USERS_CREATE
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'BFtJeZG2AprxV4EQThYjzD');
-- ADMIN/USERS_UPDATE_DETAILS
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'NPFxsWHzDUdsYqsJReC9k8');
-- ADMIN/USERS_UPDATE_PASSWORD
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'tKEqg6EMhAFb6og8VJuz7B');
-- ADMIN/USERS_UPDATE_SECURITY
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'zrijiR9osDidEX6dQFp5hV');
-- ADMIN/USERS_PROFILE
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'E5UHdKppeafy3WLn7XBpnr');

-- ADMIN/ROLE_LIST
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'J9fYxw932HbnRs5RzaYbbs');
-- ADMIN/ROLE_CREATE
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'JLEBxFv8WmocNkmmZyeyxT');
-- ADMIN/ROLE_SHOW
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'F7QiKhsph82Pq7mpKKXcKH');
-- ADMIN/ROLE_UPDATE
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'FUw9KNMVzPaQ7zh8ibJNTc');
-- ADMIN/ROLE_DELETE
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', '9vXZSdQeimR7oB3rRa4Lba');

-- ADMIN/PERMISSIONS_LIST
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'aNqYks4FyWdmNGSdvUKwfD');

-- ADMIN/STORAGE_UPLOAD
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', '8abQNKu4jXMrQPyrteBXcD');
-- ADMIN/STORAGE_DOWNLOAD
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'Fi9rbWdjGrcpLttbkLRHpL');

-- ADMIN/PEOPLE_CREATE
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', '33Eccx9gpXqbE9mCBi5596');
-- ADMIN/PEOPLE_LIST
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'oR3CgrDBrYSbCr3gb4VN9H');
-- ADMIN/PEOPLE_PHOTO_DOWNLOAD
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'hWuU6mFGoARwrXqDyJLYmu');
-- ADMIN/PEOPLE_UPDATE_BASIC_DETAILS
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'RbSBSjYGonyzSZsutsdK8d');
-- ADMIN/PEOPLE_LOAD_BASIC_DETAILS
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'FxHh98UhkgCH7PGppQMuEE');
-- ADMIN/PEOPLE_CONTACTS
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'QLuTmSyjLkGShH4Br2Csu7');
-- ADMIN/PEOPLE_CONTACTS_ADD
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', '5w4jSaVux5PHB6KCADfEcn');
-- ADMIN/PEOPLE_CONTACTS_UPDATE
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'oU6UzHMW7vQmH5XD4XwDAV');
-- ADMIN/PEOPLE_CONTACTS_DELETE
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', '7kjX5vbdA9LV8z3Vwfp5fd');
-- ADMIN/PEOPLE_CONTACTS_SHOW
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'Tmk8D9qtYZRzecjpdokRvx');
-- ADMIN/PEOPLE_CONTACTS_CHANGE_EMERGENCY
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'kzGmaq2ZLZ7REk7EPqDEht');
-- ADMIN/PEOPLE_NATIONALITIES
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'fsgshRv5gQpPy5EyqMz47J');
-- ADMIN/PEOPLE_NATIONALITIES_ADD
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'Jv9Y4RuCxv9MDx9XQp4EWo');
-- ADMIN/PEOPLE_NATIONALITIES_UPDATE
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'UhKsoKomYaF84hq6EyBwWo');
-- ADMIN/PEOPLE_NATIONALITIES_DELETE
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', '9TkPc7AKVyc27bKUnni3Wm');
-- ADMIN/PEOPLE_NATIONALITIES_SHOW
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'TGFnW4G8Z2aRwb962TGGKu');

-- ADMIN/PROJECTS_CREATE
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'mgewHChKbk5rAbbc5fAnQU');
-- ADMIN/PROJECTS_LIST
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'LGoiyMGdNGPFXhzVP7MXnf');
-- ADMIN/PROJECTS_ADD_MEMBERSHIP
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'KrMBkC2Qg5aBFo2GoTMe7z');
-- ADMIN/PROJECTS_ADD_COORDINATOR
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', '8fvxbEm9GZ96gAmF67EExy');
-- ADMIN/PROJECTS_QUERY_COORDINATORS_BY_PROJECTS
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'JEaWqpg6guams3awBJ2QTb');
-- ADMIN/PROJECT_REMOVE_MEMBER
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'B7PK6uemcSQC55EpAxE6rm');
-- ADMIN/PROJECT_REMOVE_COORDINATOR
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'gJkuitqMPw9wEnjgsNpLWA');

-- ADMIN/MASTER_DATA_READ
INSERT INTO liceo_roles_permissions (role_id, permission_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', '9EBZsdngdyPwqSJdNgPSrY');


-- #######################
-- ###   ROLES_USERS   ###
-- #######################

-- ROLE_ADMIN (john.doe@liceo.social)
INSERT INTO liceo_roles_users (role_id, user_id) VALUES ('rDCJKyPVeGLfmboVS7PkXC', 'ZLP35KRt4jm8EkaebeWjJP');
-- ROLE_USER (pedro.gutierrez@liceo.social)
INSERT INTO liceo_roles_users (role_id, user_id) VALUES ('RZ2JLgj89aFmyjv6yngmJ7', 'UAF65EbeDYf7X8CfjZfoqM');

-- #######################
-- ###      EVENTS     ###
-- #######################

INSERT INTO liceo_events
(
    id,
    version,
    aggregate_id,
    aggregate_type,
    event_type,
    event_at,
    event_by,
    data
)
VALUES
(
    'ijztYM9g6tivyPRN44sGUu', 
    1, 
    'ZLP35KRt4jm8EkaebeWjJP',
    'USER',
    'USER_CREATED',
    '2026-02-16 23:01:21.329643',
    'ZLP35KRt4jm8EkaebeWjJP',
    '{"name": "John", "role": "ROLE_ADMIN", "photo": "None", "surname": "Doe", "username": "john.doe@liceo.social", "created_at": "2026-02-16 23:01:21.329643", "created_by": "ZLP35KRt4jm8EkaebeWjJP"}'
);

INSERT INTO liceo_events
(
    id,
    version,
    aggregate_id,
    aggregate_type,
    event_type,
    event_at,
    event_by,
    data
)
VALUES
(
    'ijztYM9g6tivyPRN44sGUv', 
    1, 
    'UAF65EbeDYf7X8CfjZfoqM',
    'USER',
    'USER_CREATED',
    '2026-02-16 23:01:21.329643',
    'ZLP35KRt4jm8EkaebeWjJP',
    '{"name": "Pedro", "role": "ROLE_USER", "photo": "None", "surname": "Gutierrez", "username": "pedro.gutierrez@liceo.social", "created_at": "2026-02-16 23:01:21.329643", "created_by": "ZLP35KRt4jm8EkaebeWjJP"}'
);