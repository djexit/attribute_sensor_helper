"""Tests for the Attribute Sensor Helper sensor entity."""
from __future__ import annotations

import pytest

from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN, CONF_NAME
from homeassistant.core import HomeAssistant

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.attribute_sensor_helper.const import (
    CONF_ATTRIBUTE,
    CONF_DEVICE_CLASS,
    CONF_FORCE_UPDATE,
    CONF_ICON,
    CONF_MULTIPLIER,
    CONF_ROUND_PRECISION,
    CONF_SOURCE_ENTITY,
    CONF_STATE_CLASS,
    CONF_UNIT_OF_MEASUREMENT,
    DOMAIN,
)



async def test_sensor_lifecycle_and_updates(hass: HomeAssistant) -> None:
    """Test sensor setup and dynamic updates when source changes."""
    # Set up source entity state
    hass.states.async_set(
        "climate.heat_pump",
        "heating",
        {"tank_actual_temperature": 55.4},
    )

    # Create config entry
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_SOURCE_ENTITY: "climate.heat_pump",
            CONF_ATTRIBUTE: "tank_actual_temperature",
        },
        options={
            CONF_NAME: "CWU Temp",
            CONF_UNIT_OF_MEASUREMENT: "°C",
        },
        entry_id="test_sensor_entry",
    )
    entry.add_to_hass(hass)

    # Setup the integration
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    # Verify sensor state was created and initialized
    state = hass.states.get("sensor.cwu_temp")
    assert state is not None
    assert state.state == "55.4"
    assert state.attributes.get("unit_of_measurement") == "°C"
    assert state.attributes.get("friendly_name") == "CWU Temp"

    # Trigger a change on the source entity
    hass.states.async_set(
        "climate.heat_pump",
        "heating",
        {"tank_actual_temperature": 56.1},
    )
    await hass.async_block_till_done()

    # Check if the sensor updated
    state = hass.states.get("sensor.cwu_temp")
    assert state.state == "56.1"


async def test_sensor_unavailability(hass: HomeAssistant) -> None:
    """Test sensor behavior when source entity or attribute does not exist."""
    # Setup entry referencing non-existent entity
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_SOURCE_ENTITY: "climate.non_existent",
            CONF_ATTRIBUTE: "temp",
        },
        options={CONF_NAME: "Test Helper Sensor"},
        entry_id="test_unavail_entry",
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    # Should be unavailable because source entity doesn't exist
    state = hass.states.get("sensor.test_helper_sensor")
    assert state is not None
    assert state.state == STATE_UNAVAILABLE

    # Set state of source entity, but without the requested attribute
    hass.states.async_set("climate.non_existent", "heating", {"other_attr": 42})
    await hass.async_block_till_done()

    # Should still be unavailable because the attribute doesn't exist
    state = hass.states.get("sensor.test_helper_sensor")
    assert state.state == STATE_UNAVAILABLE

    # Set state of source entity with the requested attribute
    hass.states.async_set("climate.non_existent", "heating", {"temp": 23.5})
    await hass.async_block_till_done()

    # Should now be available
    state = hass.states.get("sensor.test_helper_sensor")
    assert state.state == "23.5"


async def test_sensor_conversions_and_math(hass: HomeAssistant) -> None:
    """Test value conversions, multiplier, and round precision."""
    hass.states.async_set(
        "sensor.raw_source",
        "active",
        {"raw_value": "12.3456"},
    )

    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_SOURCE_ENTITY: "sensor.raw_source",
            CONF_ATTRIBUTE: "raw_value",
        },
        options={
            CONF_NAME: "Math Sensor",
            CONF_MULTIPLIER: 10.0,
            CONF_ROUND_PRECISION: 2,
        },
        entry_id="test_math_entry",
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    # 12.3456 * 10 = 123.456, rounded to 2 precision is 123.46
    state = hass.states.get("sensor.math_sensor")
    assert state is not None
    assert state.state == "123.46"


async def test_sensor_handling_various_types(hass: HomeAssistant) -> None:
    """Test sensor behavior with boolean, integer, float, string, and null (None) values."""
    # 1. Test Null (None) value
    hass.states.async_set("sensor.type_source", "ok", {"val": None})

    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_SOURCE_ENTITY: "sensor.type_source",
            CONF_ATTRIBUTE: "val",
        },
        options={
            CONF_NAME: "Type Sensor",
        },
        entry_id="test_type_entry",
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    # None state is represented as unknown in HA sensor state
    state = hass.states.get("sensor.type_sensor")
    assert state is not None
    assert state.state == STATE_UNKNOWN

    # 2. Test boolean (False) - without numeric class expectations
    hass.states.async_set("sensor.type_source", "ok", {"val": False})
    await hass.async_block_till_done()
    state = hass.states.get("sensor.type_sensor")
    assert state.state == "False"

    # 3. Test boolean (True) - with numeric expectations (state_class measurement)
    # We update options to trigger reload
    hass.config_entries.async_update_entry(
        entry,
        options={
            CONF_NAME: "Type Sensor",
            CONF_STATE_CLASS: "measurement",
        },
    )
    await hass.async_block_till_done()

    # Since state_class is numeric, True should convert to 1.0 (or 1)
    hass.states.async_set("sensor.type_source", "ok", {"val": True})
    await hass.async_block_till_done()
    state = hass.states.get("sensor.type_sensor")
    assert state.state == "1"
