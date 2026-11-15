from pytest_archon import archrule

ENDPOINT_MODULES = r"liceo\..*\.adapters.endpoints"
ENDPOINT_AUTHENTICATION_MODULE = "liceo.security.authentication.adapters.endpoints"


def test_endpoints_should_not_import_low_level_business_logic():
    (
        archrule(
            name="endpoints-should-not-access-low-level-business",
            comment="endpoint should not access low level business logic",
            use_regex=True,
        )
        .match(ENDPOINT_MODULES)
        .should_not_import("..repository")
        .should_not_import("..mappers")
        .should_not_import("liceo.labs")
        .check("liceo", only_direct_imports=True)
    )


def test_endpoints_should_make_use_of_common_permissions():
    (
        archrule(
            name="endpoints-should-use-common-permissions",
            comment="endpoint should make use of has_permissions",
            use_regex=True,
        )
        .match(ENDPOINT_MODULES)
        .exclude(ENDPOINT_AUTHENTICATION_MODULE)
        .should_import("liceo.security.common.adapters.di")
        .check("liceo", only_direct_imports=True)
    )


def test_endpoints_should_make_use_of_rest_group_specs_and_open_api_permissions():
    (
        archrule(
            name="endpoints-should-use-rest-api-group-spec-and-open-api-permissions",
            comment="endpoint should make use of RestGroupSpec and open_api_permissions",
            use_regex=True,
        )
        .match(ENDPOINT_MODULES)
        .should_import("liceo.infra.adapters.rest.endpoints")
        .check("liceo", only_direct_imports=True)
    )


def test_endpoints_should_import_di():
    (
        archrule(
            name="endpoints-should-import-di",
            comment="endpoint should import di module",
            use_regex=True,
        )
        .match(ENDPOINT_MODULES)
        .should_import("..di")
        .check("liceo", only_direct_imports=True)
    )


def test_endpoints_should_import_permissions():
    (
        archrule(
            name="endpoints-should-import-permissions",
            comment="endpoint should import permissions module",
            use_regex=True,
        )
        .match(ENDPOINT_MODULES)
        .exclude(ENDPOINT_AUTHENTICATION_MODULE)
        .should_import("..permissions")
        .check("liceo", only_direct_imports=True)
    )


def test_endpoints_should_import_responses():
    (
        archrule(
            name="endpoints-should-import-responses",
            comment="endpoint should import responses module",
            use_regex=True,
        )
        .match(ENDPOINT_MODULES)
        .should_import("..responses")
        .check("liceo", only_direct_imports=True)
    )
