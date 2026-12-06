"""Tests for the Ecocito polling intervals."""

from __future__ import annotations

from datetime import timedelta
from unittest.mock import MagicMock

import pytest

from custom_components.ecocito.client import CollectionType
from custom_components.ecocito.coordinator import (
    CollectionEventsDataUpdateCoordinator,
    WasteDepotVisitsDataUpdateCoordinator,
)

_COLLECTION_TYPE = CollectionType(id="15", name="Ordures ménagères")


@pytest.mark.parametrize(
    ("year_offset", "interval"),
    [(0, timedelta(hours=6)), (-1, timedelta(days=1)), (-2, timedelta(days=1))],
)
async def test_update_interval(
    hass: object, mock_client: MagicMock, year_offset: int, interval: timedelta
) -> None:
    """The current year is polled every 6 hours, past years once a day."""
    events = CollectionEventsDataUpdateCoordinator(
        hass, mock_client, _COLLECTION_TYPE, year_offset
    )
    visits = WasteDepotVisitsDataUpdateCoordinator(hass, mock_client, year_offset)

    assert events.update_interval == interval
    assert visits.update_interval == interval
