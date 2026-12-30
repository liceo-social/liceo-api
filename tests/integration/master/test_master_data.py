from liceo.master.adapters.service import LocalMasterService


def test_list_countries_successfully():
    service = LocalMasterService()
    countries = service.list_countries()

    assert len(countries) > 1
    assert countries[0].value
    assert countries[1].label
