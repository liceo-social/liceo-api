from pytest_archon import archrule

REPOSITORY_CONTRACTS = r"liceo\..*\.application.repository"
REPOSITORY_IMPLEMENTATIONS = r"liceo\..*\.adapters.repository"


def test_repository_contracts_should_not_import_services():
    (
        archrule(
            name="repository-interfaces-should-not-import-services",
            comment="repository contracts should not import services",
            use_regex=True,
        )
        .match(REPOSITORY_CONTRACTS)
        .should_not_import("service")
        .check("liceo")
    )


def test_repository_implementations_should_not_import_services():
    (
        archrule(
            name="repository-implementations-should-not-import-services",
            comment="repository implementations should not import services",
            use_regex=True,
        )
        .match(REPOSITORY_IMPLEMENTATIONS)
        .should_not_import("service")
        .check("liceo")
    )


def test_repository_contracts_allowed_imports():
    (
        archrule(
            name="repository-contracts-allowed-imports",
            comment="repository contracts allowed imports",
            use_regex=True,
        )
        .match(REPOSITORY_CONTRACTS)
        .may_import("..application.dtos")
        .may_import("..domain.entities")
        .may_import("..domain.vo")
        .check("liceo")
    )


def test_repository_contracts_required_imports():
    (
        archrule(
            name="repository-contracts-required-imports",
            comment="repository contracts required imports",
            use_regex=True,
        )
        .match(REPOSITORY_CONTRACTS)
        .should_import("abc")
        .check("liceo.people.application")
    )
