from tabledoc import licenses


def test_every_known_license_has_its_url_title_and_terms():
    for id_, entry in licenses.KNOWN.items():
        assert entry["id"] == id_
        assert entry["url"].startswith("https://"), id_
        assert entry["title"], id_
        for term in ("commercial_use", "share_alike", "attribution_required"):
            assert isinstance(entry[term], bool), (id_, term)


def test_government_licenses_outside_japan_are_known():
    for id_ in ("CC-BY-3.0-AU", "OGL-UK-3.0", "OGL-Canada-2.0", "etalab-2.0", "DL-DE-BY-2.0", "DL-DE-ZERO-2.0", "OGDL-Taiwan-1.0", "AU-OPEN-GNAF"):
        assert licenses.known({"id": id_}), id_
    assert licenses.known({"id": "DL-DE-ZERO-2.0"})["attribution_required"] is False
