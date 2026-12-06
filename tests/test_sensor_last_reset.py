"""Tests for the last_reset of the Ecocito total sensors."""

from __future__ import annotations

import dataclasses
from datetime import UTC, datetime
from unittest.mock import MagicMock

import pytest
from homeassistant.components.sensor import SensorStateClass

from custom_components.ecocito.client import CollectionType
from custom_components.ecocito.sensor import (
    EcocitoSensor,
    _build_collection_type_sensor_descriptions,
    _build_waste_depot_sensor_descriptions,
)

PERIOD_START = datetime(2026, 1, 1, tzinfo=UTC)


def _sensors() -> list[EcocitoSensor]:
    coordinator = MagicMock()
    coordinator.config_entry.entry_id = "entry"
    coordinator.period_start = PERIOD_START
    descriptions = [
        *_build_collection_type_sensor_descriptions(
            CollectionType(id="15", name="Ordures ménagères"), 0
        ),
        *_build_waste_depot_sensor_descriptions(0),
    ]
    return [EcocitoSensor(coordinator, description) for description in descriptions]


@pytest.mark.parametrize(
    "sensor", _sensors(), ids=lambda sensor: sensor.entity_description.key
)
def test_last_reset_only_for_totals(sensor: EcocitoSensor) -> None:
    if sensor.entity_description.state_class == SensorStateClass.TOTAL:
        assert sensor.last_reset == PERIOD_START
    else:
        assert sensor.last_reset is None


def test_last_reset_none_without_state_class() -> None:
    coordinator = MagicMock()
    coordinator.config_entry.entry_id = "entry"
    coordinator.period_start = PERIOD_START
    description = _build_waste_depot_sensor_descriptions(0)[0]
    sensor = EcocitoSensor(
        coordinator, dataclasses.replace(description, state_class=None)
    )
    assert sensor.last_reset is None
