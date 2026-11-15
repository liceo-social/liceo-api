from pytest_archon import archrule

REQUEST_PACKAGES = r"liceo\..*\.adapters.requests"


def test_requests_should_not_use_mappers():
    (
        archrule(
            name="endpoint requests",
            comment="endpoint requests can't use service mappers",
            use_regex=True,
        )
        .exclude("liceo.mail")
        .match(REQUEST_PACKAGES)
        .should_not_import("..adapters.mappers")
        .check("liceo")
    )
