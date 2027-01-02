"""Test provider composition and scoped domain access."""

from datetime import datetime, timedelta
from typing import cast
from unittest.mock import Mock

import pytest
from pytest_mock import MockerFixture

from alder.domain.household import Household
from alder.persistence import (
    FixtureSource,
    Persistence,
    PersistenceBackend,
    PersistenceConfig,
    PersistenceConfigurationError,
    open_persistence,
)
from alder.persistence.client import DocumentClient
from alder.persistence.errors import DocumentNotFoundError
from alder.persistence.fixtures import fixture_id
from alder.persistence.mapping import HOUSEHOLD_MAPPER
from alder.persistence.memory import InMemoryDocumentClient
from local_data import DATE_BASE_LINE
from tests.fixtures import load_fixtures
from tests.identifiers import sample_id


def test_default_memory_has_no_fixtures(mocker: MockerFixture) -> None:
    """R-BICEP: Boundary."""
    load = mocker.patch("alder.persistence.factory._local_documents")
    with open_persistence(PersistenceConfig()) as db:
        assert db.households.list() == []
    load.assert_not_called()


def test_independent_persistence_instances() -> None:
    """R-BICEP: Right."""
    with (
        open_persistence(PersistenceConfig()) as first,
        open_persistence(PersistenceConfig()) as second,
    ):
        household = Household.create(name="Home")
        first.households.put(household)
        assert second.households.list() == []


def test_local_fixture_composition() -> None:
    """R-BICEP: Cross-check."""
    fixtures = load_fixtures()
    with open_persistence(
        PersistenceConfig(fixtures=FixtureSource.LOCAL)
    ) as db:
        assert {row.model.household_id for row in db.households.list()} == {
            model.household_id for model in fixtures.households
        }
        for household in fixtures.households:
            identifier = household.household_id
            scoped = db.household(identifier)
            assert scoped.household.model == household
            assert {item.model.space_id for item in scoped.spaces.list()} == {
                item.space_id
                for item in fixtures.spaces
                if item.household_id == identifier
            }
            assert {
                item.model.activity_id for item in scoped.activities.list()
            } == {
                item.activity_id
                for item in fixtures.activities
                if item.household_id == identifier
            }
            assert {
                item.model.calendar_id for item in scoped.calendar.list()
            } == {
                item.calendar_id
                for item in fixtures.calendar_entries
                if item.household_id == identifier
            }
            assert {
                item.model.membership_id for item in scoped.memberships.list()
            } == {
                item.membership_id
                for item in fixtures.memberships
                if item.household_id == identifier
            }
            assert {
                item.event_id
                for item in scoped.events.list(
                    since=min(event.effective for event in fixtures.events),
                    before=max(event.effective for event in fixtures.events)
                    + timedelta(microseconds=1),
                )
            } == {
                item.event_id
                for item in fixtures.events
                if item.household_id == identifier
            }
        at = datetime.fromisoformat(DATE_BASE_LINE)
        assert db.members.context(
            fixture_id("member", "lurch"), at=at
        ).household_ids == {fixture_id("household", "addams")}


def test_household_lookup_is_selective() -> None:
    """R-BICEP: Cross-check."""
    household = Household.create(name="Home")
    client = Mock(
        spec=DocumentClient,
        wraps=InMemoryDocumentClient([HOUSEHOLD_MAPPER.to_document(household)]),
    )
    scoped = Persistence(client).household(household.household_id)
    assert scoped.household.model == household
    client.get.assert_called_once_with(household.household_id)
    client.query.assert_not_called()
    client.fetch.assert_not_called()


def test_unknown_household() -> None:
    """R-BICEP: Error."""
    with (
        open_persistence(PersistenceConfig()) as db,
        pytest.raises(DocumentNotFoundError),
    ):
        db.household(sample_id("household-absent"))


def test_incorrect_household_result() -> None:
    """R-BICEP: Error."""
    client = Mock(spec=DocumentClient)
    other = Household.create(name="Other")
    client.get.return_value = InMemoryDocumentClient(
        [HOUSEHOLD_MAPPER.to_document(other)]
    ).get(other.household_id)
    with pytest.raises(DocumentNotFoundError):
        Persistence(client).household(sample_id("household-absent"))


def test_invalid_household_namespace() -> None:
    """R-BICEP: Error."""
    client = Mock(spec=DocumentClient)
    with pytest.raises(ValueError, match="namespace"):
        Persistence(client).household(sample_id("member-1"))
    client.get.assert_not_called()


@pytest.mark.parametrize(
    ("config", "message"),
    [
        (
            PersistenceConfig(backend=cast(PersistenceBackend, "unknown")),
            "backend",
        ),
        (
            PersistenceConfig(fixtures=cast(FixtureSource, "unknown")),
            "fixture source",
        ),
    ],
)
def test_invalid_persistence_configuration(
    config: PersistenceConfig, message: str
) -> None:
    """R-BICEP: Error."""
    with (
        pytest.raises(PersistenceConfigurationError, match=message),
        open_persistence(config),
    ):
        pass


def test_missing_local_fixture_source(mocker: MockerFixture) -> None:
    """R-BICEP: Error."""
    mocker.patch(
        "alder.persistence.factory.import_module",
        side_effect=ModuleNotFoundError(name="local_data"),
    )
    with (
        pytest.raises(
            PersistenceConfigurationError, match="development checkout"
        ),
        open_persistence(PersistenceConfig(fixtures=FixtureSource.LOCAL)),
    ):
        pass


def test_fixture_import_failure_is_propagated(mocker: MockerFixture) -> None:
    """R-BICEP: Error."""
    mocker.patch(
        "alder.persistence.factory.import_module",
        side_effect=ModuleNotFoundError(
            "missing dependency", name="dependency"
        ),
    )
    with (
        pytest.raises(ModuleNotFoundError, match="missing dependency"),
        open_persistence(PersistenceConfig(fixtures=FixtureSource.LOCAL)),
    ):
        pass
