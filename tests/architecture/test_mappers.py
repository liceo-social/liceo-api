from pytest_archon import archrule

MAPPER_PACKAGES = r"liceo\..*\.adapters.mappers"


def test_mappers_should_not_import_fastapi():
    (
        archrule(
            name="mappers-should-not-import-fastapi",
            comment="mappers should not import fastapi",
            use_regex=True,
        )
        .match(MAPPER_PACKAGES)
        .should_not_import("fastapi")
        .check("liceo")
    )


def test_mappers_should_not_import_responses():
    (
        archrule(
            name="mappers-should-not-import-responses",
            comment="mappers are not meant to map responses",
            use_regex=True,
        )
        .match(MAPPER_PACKAGES)
        .should_not_import("responses")
        .check("liceo")
    )
