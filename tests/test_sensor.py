"""Tests for the Ecocito sensor descriptions."""

from __future__ import annotations

import pytest
from homeassistant.components.sensor import SensorStateClass

from custom_components.ecocito.client import CollectionType
from custom_components.ecocito.sensor import (
    _build_collection_type_sensor_descriptions,
    _build_waste_depot_sensor_descriptions,
)

GARBAGE = CollectionType(id="15", name="Ordures ménagères")
UNKNOWN = CollectionType(id="99", name="Biodéchets")


@pytest.mark.parametrize("collection_type", [GARBAGE, UNKNOWN])
def test_current_year_collection_sensors(collection_type: CollectionType) -> None:
    descriptions = _build_collection_type_sensor_descriptions(collection_type, 0)
    assert {d.key: d.state_class for d in descriptions} == {
        f"collection_count_{collection_type.id}": SensorStateClass.TOTAL,
        f"collection_total_{collection_type.id}": SensorStateClass.TOTAL,
        f"latest_collection_{collection_type.id}": SensorStateClass.MEASUREMENT,
    }


@pytest.mark.parametrize("collection_type", [GARBAGE, UNKNOWN])
@pytest.mark.parametrize("year_offset", [-1, -2])
def test_past_year_collection_sensors_have_no_state_class(
    collection_type: CollectionType, year_offset: int
) -> None:
    descriptions = _build_collection_type_sensor_descriptions(
        collection_type, year_offset
    )
    n = abs(year_offset)
    # Keys (and so unique ids) are unchanged; only the state class is dropped.
    assert {d.key: d.state_class for d in descriptions} == {
        f"collection_count_{collection_type.id}_n{n}": None,
        f"collection_total_{collection_type.id}_n{n}": None,
    }


def test_current_year_waste_depot_sensor() -> None:
    descriptions = _build_waste_depot_sensor_descriptions(0)
    assert {d.key: d.state_class for d in descriptions} == {
        "waste_deposit_visit": SensorStateClass.TOTAL,
    }


@pytest.mark.parametrize("year_offset", [-1, -2])
def test_past_year_waste_depot_sensor_has_no_state_class(year_offset: int) -> None:
    descriptions = _build_waste_depot_sensor_descriptions(year_offset)
    assert {d.key: d.state_class for d in descriptions} == {
        f"waste_deposit_visit_n{abs(year_offset)}": None,
    }
