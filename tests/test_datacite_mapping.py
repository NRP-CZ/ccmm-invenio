# SPDX-FileCopyrightText: 2026 CESNET z.s.p.o
# SPDX-License-Identifier: MIT

"""DataCite JSON -> CCMM metadata (moved here from oarepo-related-resources' DataCite resolver)."""

from __future__ import annotations

import json
from unittest.mock import Mock

import oarepo_related_resources.services as services
import pytest
from invenio_rdm_records.services.schemas.metadata import FundingSchema, RightsSchema
from marshmallow import ValidationError
from oarepo_related_resources.resolvers.base import ResolverProblem, ResolverProblemLevel

from ccmm_invenio.related_resources import datacite as datacite_module
from ccmm_invenio.related_resources.datacite import DataCiteMapping, map_datacite, map_datacite_access
from ccmm_invenio.resources.deserializers import datacite as deserializer_module
from ccmm_invenio.resources.deserializers.datacite import DataCiteJSONDeserializer


def test_datacite_descriptions_and_subjects(app, monkeypatch):
    mapping = DataCiteMapping({})
    mapping.metadata = {
        "descriptions": [
            {"descriptionType": "Abstract", "description": "Main abstract"},
            {"descriptionType": "Methods", "description": "Used methods", "lang": "en"},
            {"descriptionType": "Other", "description": "Missing language"},
        ],
        "subjects": [
            {"subject": "biology"},
            {"subject": "biology"},
            {"subject": "chemistry"},
            "invalid",
        ],
    }
    monkeypatch.setattr(datacite_module, "vocabulary_entry_exists", Mock(return_value=True))
    monkeypatch.setattr(datacite_module, "resolve_language", Mock(return_value="eng"))

    mapping.resolve_description()
    mapping.resolve_additional_descriptions()
    mapping.resolve_subjects()

    assert mapping.processed_metadata == {
        "description": "Main abstract",
        "additional_descriptions": [
            {
                "type": {"id": "methods"},
                "description": "Used methods",
                "lang": {"id": "eng"},
            }
        ],
        "subjects": [{"subject": "biology"}, {"subject": "chemistry"}],
    }


@pytest.mark.parametrize("unusable", [None, "", "   ", ["a list"], {"an": "object"}])
def test_datacite_unusable_abstract_is_skipped(app, unusable):
    """An abstract that is not a non-empty text is reported and skipped, the next usable one is taken."""
    mapping = DataCiteMapping(
        {
            "descriptions": [
                {"descriptionType": "Abstract", "description": unusable},
                {"descriptionType": "Abstract", "description": "Usable abstract"},
            ]
        }
    )

    mapping.resolve_description()

    assert mapping.processed_metadata == {"description": "Usable abstract"}
    assert [p.level for p in mapping.problems] == [datacite_module.ResolverProblemLevel.INFO]


def test_datacite_other_abstracts_are_additional_descriptions(app, monkeypatch):
    """The first abstract is the main description, the other languages must not get lost."""
    monkeypatch.setattr(datacite_module, "vocabulary_entry_exists", Mock(return_value=True))
    monkeypatch.setattr(datacite_module, "resolve_language", Mock(return_value="eng"))
    mapping = DataCiteMapping(
        {
            "descriptions": [
                {"descriptionType": "Abstract", "description": "Czech abstract", "lang": "ces"},
                {"descriptionType": "Abstract", "description": "English abstract", "lang": "eng"},
                {"descriptionType": "Abstract", "description": "Czech abstract", "lang": "ces"},
            ]
        }
    )

    mapping.resolve_description()
    mapping.resolve_additional_descriptions()

    assert mapping.processed_metadata["description"] == "Czech abstract"
    assert mapping.processed_metadata["additional_descriptions"] == [
        {"type": {"id": "abstract"}, "description": "English abstract", "lang": {"id": "eng"}}
    ]


def test_datacite_no_usable_abstract(app):
    mapping = DataCiteMapping({"descriptions": [{"descriptionType": "Abstract", "description": None}]})

    mapping.resolve_description()

    assert "description" not in mapping.processed_metadata
    assert len(mapping.problems) == 1


def test_datacite_related_titles_and_contributors(app, monkeypatch):
    mapping = DataCiteMapping({})
    mapping.metadata = {
        "titles": [
            {"title": "Main title"},
            {"title": "Translated title", "titleType": "TranslatedTitle", "lang": "cs"},
        ],
        "relatedIdentifiers": [
            {
                "relatedIdentifier": "10.1234/related",
                "relatedIdentifierType": "DOI",
                "relationType": "References",
                "resourceTypeGeneral": "Dataset",
            }
        ],
        "contributors": [{"name": "Lovelace, Ada", "contributorType": "Editor"}],
    }
    monkeypatch.setattr(
        datacite_module,
        "lookup_vocabulary_by_prop",
        Mock(side_effect=["translated-title", "references", "editor"]),
    )
    monkeypatch.setattr(
        datacite_module,
        "lookup_vocabulary_by_prop_handle_multiple",
        Mock(return_value="dataset"),
    )
    monkeypatch.setattr(datacite_module, "resolve_language", Mock(return_value="ces"))

    mapping.resolve_additional_titles()
    mapping.resolve_related_identifiers()
    mapping.resolve_contributors()

    assert mapping.processed_metadata == {
        "additional_titles": [
            {
                "title": "Translated title",
                "type": {"id": "translated-title"},
                "lang": {"id": "ces"},
            }
        ],
        "related_identifiers": [
            {
                "identifier": "10.1234/related",
                "scheme": "doi",
                "relation_type": {"id": "references"},
                "resource_type": {"id": "dataset"},
            }
        ],
        "contributors": [
            {
                "person_or_org": {
                    "name": "Lovelace, Ada",
                    "type": "personal",
                    "given_name": "Ada",
                    "family_name": "Lovelace",
                },
                "role": {"id": "editor"},
            }
        ],
    }


def test_datacite_affiliations_and_name_identifiers(app, monkeypatch):
    mapping = DataCiteMapping({})
    monkeypatch.setattr(services, "resolve_orcid", Mock(return_value={"id": "0000-0001"}))

    assert (
        mapping._resolve_datacite_affiliations(
            [
                "Institute",
                "Institute",
                {"affiliationIdentifierScheme": "ROR", "affiliationIdentifier": "01abc"},
                {"name": "Named institute"},
            ]
        ),
        mapping._resolve_datacite_name_identifiers(
            name_identifiers=[
                {"nameIdentifier": "https://orcid.org/0000-0001", "nameIdentifierScheme": "ORCID"},
                {"nameIdentifier": "https://orcid.org/0000-0001", "nameIdentifierScheme": "ORCID"},
                {"nameIdentifier": "ignored", "nameIdentifierScheme": "unknown"},
            ]
        ),
    ) == (
        [{"name": "Institute"}, {"name": "01abc"}, {"name": "Named institute"}],
        [{"identifier": "0000-0001", "scheme": "orcid"}],
    )


@pytest.mark.parametrize(
    ("titles", "title"),
    [
        # DataCite REST API sends the titleType of the main title as null
        ([{"title": "Main", "titleType": None}, {"title": "Alt", "titleType": "AlternativeTitle"}], "Main"),
        # no main title - the first title is used
        ([{"title": None}, {"title": "Alt", "titleType": "AlternativeTitle"}], "Alt"),
    ],
)
def test_datacite_title(app, monkeypatch, titles, title):
    mapping = DataCiteMapping({})
    mapping.metadata = {"titles": titles}
    monkeypatch.setattr(datacite_module, "lookup_vocabulary_by_prop", Mock(return_value="alternative-title"))

    mapping.resolve_title()
    mapping.resolve_additional_titles()

    assert mapping.processed_metadata["title"] == title
    # a title is never repeated in the additional titles
    assert title not in [t["title"] for t in mapping.processed_metadata.get("additional_titles", [])]


def test_datacite_additional_title_without_value_is_omitted(app, monkeypatch):
    mapping = DataCiteMapping({})
    mapping.metadata = {"titles": [{"title": "Main"}, {"title": None, "titleType": "AlternativeTitle"}]}
    monkeypatch.setattr(datacite_module, "lookup_vocabulary_by_prop", Mock(return_value="alternative-title"))

    mapping.resolve_title()
    mapping.resolve_additional_titles()

    assert "additional_titles" not in mapping.processed_metadata


def test_datacite_repeated_identifiers_are_dropped(app):
    """Zenodo has the DOI also as an alternate identifier; the schema refuses it twice, it isn't worth a problem."""
    mapping = DataCiteMapping(
        {
            "identifiers": [
                {"identifier": "10.1234/ABC", "identifierType": "DOI"},
                {"identifier": "10.1234/abc", "identifierType": "DOI"},
                {"identifier": "https://doi.org/10.1234/abc", "identifierType": "DOI"},
                {"identifier": "10.1234/other", "identifierType": "DOI"},
                {"identifier": "ark:/99999/AbC", "identifierType": "ARK"},
                {"identifier": "ark:/99999/abc", "identifierType": "ARK"},
            ]
        }
    )

    mapping.resolve_identifiers()

    assert mapping.processed_metadata["identifiers"] == [
        {"identifier": "10.1234/ABC", "scheme": "doi"},
        {"identifier": "10.1234/other", "scheme": "doi"},
        {"identifier": "ark:/99999/AbC", "scheme": "ark"},
        {"identifier": "ark:/99999/abc", "scheme": "ark"},
    ]
    assert mapping.problems == []


def test_datacite_repeated_sizes_and_formats_are_dropped(app):
    """Dataverse lists the size and format of every file, so the same values repeat."""
    mapping = DataCiteMapping(
        {"sizes": ["10", "20", "10"], "formats": ["text/plain", "application/pdf", "text/plain", "text/plain"]}
    )

    mapping.resolve_sizes()
    mapping.resolve_formats()

    assert mapping.processed_metadata == {"sizes": ["10", "20"], "formats": ["text/plain", "application/pdf"]}


def test_datacite_plain_string_sizes_and_formats_are_not_split(app):
    """The record schema rejects them later."""
    mapping = DataCiteMapping({"sizes": "10 MB", "formats": "text/plain"})

    mapping.resolve_sizes()
    mapping.resolve_formats()

    assert mapping.processed_metadata == {"sizes": "10 MB", "formats": "text/plain"}


def test_datacite_rights(app, monkeypatch):
    """A license from the vocabulary if possible, else free text; access statements are not licenses."""
    monkeypatch.setattr(datacite_module, "vocabulary_entry_exists", lambda _type, code: code == "cc-by-4.0")
    mapping = DataCiteMapping(
        {
            "rightsList": [
                {"rightsIdentifier": "CC-BY-4.0", "rights": "ignored", "rightsUri": "https://example.org/ignored"},
                {"rights": "Unknown code", "rightsIdentifier": "unknown", "rightsUri": "https://example.org/unknown"},
                {"rights": " Text only\n"},
                {"rights": "Text only"},
                {"rightsUri": "https://example.org/url-only"},
                {"rights": "Link is not a url", "rightsUri": "ftp.example.org/not-a-url"},
                {"rightsUri": "not-a-url"},
                {"rightsUri": "info:eu-repo/semantics/openAccess"},
                {"rights": "Open Access", "rightsUri": "info:eu-repo/semantics/openAccess"},
                {"rights": "   "},
                "invalid",
            ]
        }
    )

    mapping.resolve_rights()

    assert mapping.processed_metadata["rights"] == [
        {"id": "cc-by-4.0"},
        {"title": {"en": "Unknown code"}, "link": "https://example.org/unknown"},
        {"title": {"en": "Text only"}},
        {"title": {"en": "https://example.org/url-only"}, "link": "https://example.org/url-only"},
        {"title": {"en": "Link is not a url"}},
    ]
    # a problem would send the user to the form to fix the metadata, nothing is wrong here
    assert mapping.problems == []

    # the output is what the record schema accepts
    RightsSchema(many=True).load(mapping.processed_metadata["rights"])


def test_datacite_only_access_statements_give_no_rights(app):
    mapping = DataCiteMapping({"rightsList": [{"rightsUri": "info:eu-repo/semantics/restrictedAccess"}]})

    mapping.resolve_rights()

    assert "rights" not in mapping.processed_metadata


AVAILABLE_LATER = [{"type": {"id": "available"}, "date": "2999-01-01"}]
AVAILABLE_BEFORE = [{"type": {"id": "available"}, "date": "2020-01-01"}]
EMBARGOED_UNTIL_LATER = {
    "record": "public",
    "files": "restricted",
    "embargo": {"active": True, "until": "2999-01-01"},
}
EMBARGO_OVER = {"record": "public", "files": "public", "embargo": {"active": False, "until": "2020-01-01"}}


@pytest.mark.parametrize(
    ("statement", "dates", "expected"),
    [
        ("openAccess", [], {"access": {"record": "public", "files": "public"}}),
        ("restrictedAccess", [], {"access": {"record": "public", "files": "restricted"}}),
        ("closedAccess", [], {"access": {"record": "public", "files": "public"}, "files": {"enabled": False}}),
        ("embargoedAccess", AVAILABLE_LATER, {"access": EMBARGOED_UNTIL_LATER}),
        ("embargoedAccess", AVAILABLE_BEFORE, {"access": EMBARGO_OVER}),
        ("embargoedAccess", [], {"access": {"record": "public", "files": "restricted"}}),
        ("somethingElse", [], {}),
    ],
)
def test_datacite_access_statement_gives_the_record_access(statement, dates, expected):
    rights = [{"rights": "CC", "rightsIdentifier": "cc-by-4.0"}, {"rightsUri": f"info:eu-repo/semantics/{statement}"}]

    assert map_datacite_access({"rightsList": rights}, {"dates": dates}) == expected


@pytest.mark.parametrize("attributes", [{}, {"rightsList": None}, {"rightsList": ["invalid", {"rights": "Text"}]}])
def test_datacite_without_an_access_statement_keeps_the_default_access(attributes):
    assert map_datacite_access(attributes, {}) == {}


def test_deserializer_sets_the_access(app, monkeypatch):
    monkeypatch.setattr(deserializer_module, "map_datacite", lambda _attributes: ({"title": "T"}, []))
    document = {"rightsList": [{"rightsUri": "info:eu-repo/semantics/restrictedAccess"}]}

    assert DataCiteJSONDeserializer().deserialize(json.dumps(document)) == {
        "metadata": {"title": "T"},
        "access": {"record": "public", "files": "restricted"},
    }


def test_datacite_invalid_values_are_omitted(app, monkeypatch):
    """Values the record schema would reject are dropped, the rest of the record is kept."""
    mapping = DataCiteMapping({})
    mapping.metadata = {
        "relatedIdentifiers": [
            {"relationType": "IsCitedBy", "relatedIdentifierType": "DOI"},
            {"relationType": "References", "relatedIdentifier": ["10.1234/a"], "relatedIdentifierType": "DOI"},
            {"relationType": "References", "relatedIdentifier": "10.1234/valid", "relatedIdentifierType": "DOI"},
        ],
        "dates": [{"date": "", "dateType": "Issued"}, {"date": "2020-01-31", "dateType": "Issued"}],
        "identifiers": [
            {"identifier": "CEH:EIDC:#1406898956642", "identifierType": "URN"},
            {"identifier": "urn:nbn:cz:123", "identifierType": "URN"},
        ],
    }
    monkeypatch.setattr(
        datacite_module, "lookup_vocabulary_by_prop", Mock(side_effect=lambda _vocab, value: value.lower())
    )
    monkeypatch.setattr(datacite_module, "lookup_vocabulary_by_prop_handle_multiple", Mock(return_value=None))

    mapping.resolve_related_identifiers()
    mapping.resolve_dates()
    mapping.resolve_identifiers()

    assert mapping.processed_metadata == {
        "related_identifiers": [
            {"identifier": "10.1234/valid", "scheme": "doi", "relation_type": {"id": "references"}},
        ],
        "dates": [{"date": "2020-01-31", "type": {"id": "issued"}}],
        "identifiers": [{"identifier": "urn:nbn:cz:123", "scheme": "urn"}],
    }
    # dropped values are reported, but not as errors
    assert len(mapping.problems) == 4
    assert {p.level for p in mapping.problems} == {datacite_module.ResolverProblemLevel.INFO}


def test_map_datacite_returns_metadata_and_problems(app, monkeypatch):
    monkeypatch.setattr(datacite_module, "lookup_vocabulary_by_prop_handle_multiple", Mock(return_value=None))
    metadata, problems = map_datacite({"titles": [{"title": "Main"}], "publisher": {"name": "Pub"}})

    assert metadata["title"] == "Main"
    assert metadata["publisher"] == "Pub"
    # the unmapped resource type falls back to the default and is reported
    assert metadata["resource_type"] == {"id": app.config["RELATED_RESOURCES_DEFAULT_RESOURCE_TYPE"]}
    assert [p.level for p in problems] == [ResolverProblemLevel.WARNING]


def test_datacite_funding(app, monkeypatch):
    """Every reference is kept with its award, also two awards of one funder; only a known ROR becomes the id."""
    monkeypatch.setattr(datacite_module, "service_item_exists", lambda _service, ror: ror == "024d6js02")
    uk = {"funderName": "Charles University", "funderIdentifier": "024d6js02", "funderIdentifierType": "ROR"}
    mapping = DataCiteMapping(
        {
            "fundingReferences": [
                {**uk, "awardNumber": "131224", "awardTitle": "QM4ST", "awardUri": "https://example.org/131224"},
                {**uk, "funderIdentifier": "https://ror.org/024d6js02", "awardNumber": "295023"},
                {"funderName": "Unknown ROR", "funderIdentifier": "037n8p820", "funderIdentifierType": "ROR"},
                {"funderName": "Crossref", "funderIdentifier": "10.13039/1", "funderIdentifierType": "Crossref"},
                {"funderIdentifier": "037n8p820", "funderIdentifierType": "ROR", "awardNumber": "no name, unknown ROR"},
                "invalid",
            ]
        }
    )

    mapping.resolve_funding()

    assert mapping.processed_metadata["funding"] == [
        {
            "funder": {"name": "Charles University", "id": "024d6js02"},
            "award": {
                "number": "131224",
                "title": {"en": "QM4ST"},
                "identifiers": [{"identifier": "https://example.org/131224", "scheme": "url"}],
            },
        },
        {"funder": {"name": "Charles University", "id": "024d6js02"}, "award": {"number": "295023"}},
        {"funder": {"name": "Unknown ROR"}},
        {"funder": {"name": "Crossref"}},
    ]
    assert len(mapping.problems) == 1

    # the output is what the record schema accepts
    FundingSchema(many=True).load(mapping.processed_metadata["funding"])


def test_datacite_funding_omitted_parts_are_reported(app, monkeypatch):
    """An omitted funder or award URI is reported, with the identifier or the reason (never 'None')."""
    monkeypatch.setattr(datacite_module, "service_item_exists", lambda _service, _ror: False)
    mapping = DataCiteMapping(
        {
            "fundingReferences": [
                # no award number or title - RDM can not keep the award uri alone
                {"funderName": "Funder", "awardUri": "https://example.org/award"},
                # an identifier RDM has no counterpart for and no funder name
                {"funderIdentifier": "10.13039/1", "funderIdentifierType": "Crossref", "awardNumber": "1"},
                # neither a funder name nor an identifier
                {"awardNumber": "2"},
            ]
        }
    )

    mapping.resolve_funding()

    assert mapping.processed_metadata["funding"] == [{"funder": {"name": "Funder"}}]
    messages = [p.message for p in mapping.problems]
    assert len(messages) == 3
    assert "https://example.org/award" in messages[0]
    assert "10.13039/1" in messages[1]
    assert "None" not in "".join(messages)


def test_datacite_funding_keeps_unknown_ror_when_configured(app, monkeypatch):
    monkeypatch.setitem(app.config, "CCMM_FETCH_IDENTIFIERS", True)  # noqa
    mapping = DataCiteMapping(
        {"fundingReferences": [{"funderName": "MSMT", "funderIdentifier": "037n8p820", "funderIdentifierType": "ROR"}]}
    )

    mapping.resolve_funding()

    assert mapping.processed_metadata["funding"] == [{"funder": {"name": "MSMT", "id": "037n8p820"}}]


def test_related_resources_ui_schema_is_configured(app):
    """ccmm-invenio's initial_config wins over the RDM default of oarepo-related-resources (setdefault)."""
    assert app.config["RELATED_RESOURCES_RECORD_UI_SCHEMA"] == (
        "ccmm_invenio.resources.serializers.ui.related_resources.CCMMRelatedResourceUISchema"
    )


@pytest.mark.parametrize(
    "document",
    [
        {"titles": [{"title": "Main"}]},
        # the DataCite REST API response is accepted as well
        {"data": {"attributes": {"titles": [{"title": "Main"}]}}},
    ],
)
def test_deserializer_maps_attributes(app, monkeypatch, document):
    mapper = Mock(return_value=({"title": "Main"}, []))
    monkeypatch.setattr(deserializer_module, "map_datacite", mapper)

    assert DataCiteJSONDeserializer().deserialize(json.dumps(document).encode()) == {"metadata": {"title": "Main"}}
    mapper.assert_called_once_with({"titles": [{"title": "Main"}]})


def test_deserializer_fails_on_mapping_errors(app, monkeypatch):
    problems = [
        ResolverProblem(resolver="Datacite", message="dropped", level=ResolverProblemLevel.INFO),
        ResolverProblem(resolver="Datacite", message="broken creators", level=ResolverProblemLevel.ERROR),
    ]
    monkeypatch.setattr(deserializer_module, "map_datacite", Mock(return_value=({}, problems)))

    with pytest.raises(ValidationError) as exc:
        DataCiteJSONDeserializer().deserialize(b"{}")
    assert exc.value.messages == ["broken creators"]


@pytest.mark.parametrize(
    "document",
    [
        [],
        # a REST API response whose attributes are missing / null / not an object
        {"data": {}},
        {"data": {"attributes": None}},
        {"data": {"attributes": ["not", "an", "object"]}},
    ],
)
def test_deserializer_rejects_non_object(app, document):
    """Not an attributes object (also after unwrapping a REST API response) is a validation error, not a crash."""
    with pytest.raises(ValidationError):
        DataCiteJSONDeserializer().deserialize(json.dumps(document).encode())
