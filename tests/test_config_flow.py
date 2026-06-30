"""Tests for the Attribute Sensor Helper config flow."""
from __future__ import annotations

from unittest.mock import patch
import pytest

from homeassistant import config_entries, data_entry_flow
from homeassistant.const import CONF_NAME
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



async def test_full_config_flow(hass: HomeAssistant) -> None:
    """Test the full config flow from user setup to entry creation."""
    # Set up source entity state in HA
    hass.states.async_set(
        "climate.heat_pump",
        "heating",
        {"tank_actual_temperature": 55.4},
    )

    # 1. Initialize user step (entity selection)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] == data_entry_flow.FlowResultType.FORM
    assert result["step_id"] == "user"

    # 2. Select the source entity
    result2 = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_SOURCE_ENTITY: "climate.heat_pump"},
    )
    assert result2["type"] == data_entry_flow.FlowResultType.FORM
    assert result2["step_id"] == "attribute"

    # 3. Select attribute and set other options
    with patch(
        "custom_components.attribute_sensor_helper.async_setup_entry",
        return_value=True,
    ) as mock_setup_entry:
        result3 = await hass.config_entries.flow.async_configure(
            result2["flow_id"],
            {
                CONF_ATTRIBUTE: "tank_actual_temperature",
                CONF_NAME: "CWU Temp",
                CONF_UNIT_OF_MEASUREMENT: "°C",
                CONF_MULTIPLIER: 1.0,
                CONF_ROUND_PRECISION: 1,
            },
        )
        await hass.async_block_till_done()

    assert result3["type"] == data_entry_flow.FlowResultType.CREATE_ENTRY
    assert result3["title"] == "CWU Temp"
    assert result3["data"] == {
        CONF_SOURCE_ENTITY: "climate.heat_pump",
        CONF_ATTRIBUTE: "tank_actual_temperature",
    }
    assert result3["options"] == {
        CONF_NAME: "CWU Temp",
        CONF_UNIT_OF_MEASUREMENT: "°C",
        CONF_DEVICE_CLASS: None,
        CONF_STATE_CLASS: None,
        CONF_ICON: None,
        CONF_MULTIPLIER: 1.0,
        CONF_ROUND_PRECISION: 1,
        CONF_FORCE_UPDATE: False,
    }
    assert len(mock_setup_entry.mock_calls) == 1


async def test_options_flow(hass: HomeAssistant) -> None:
    """Test options flow for editing settings after setup."""
    # Create a config entry
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_SOURCE_ENTITY: "climate.heat_pump",
            CONF_ATTRIBUTE: "tank_actual_temperature",
        },
        options={
            CONF_NAME: "CWU Temp",
            CONF_UNIT_OF_MEASUREMENT: "°C",
            CONF_FORCE_UPDATE: False,
        },
        entry_id="mock_entry_id",
    )
    entry.add_to_hass(hass)

    # Setup the integration
    with patch(
        "custom_components.attribute_sensor_helper.async_setup_entry",
        return_value=True,
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    # 1. Initialize options flow
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] == data_entry_flow.FlowResultType.FORM
    assert result["step_id"] == "init"

    # 2. Change options
    with patch(
        "custom_components.attribute_sensor_helper.async_setup_entry",
        return_value=True,
    ):
        result2 = await hass.config_entries.options.async_configure(
            result["flow_id"],
            {
                CONF_NAME: "New CWU Temp",
                CONF_UNIT_OF_MEASUREMENT: "°F",
                CONF_FORCE_UPDATE: True,
            },
        )
        await hass.async_block_till_done()

    assert result2["type"] == data_entry_flow.FlowResultType.CREATE_ENTRY
    assert entry.options == {
        CONF_NAME: "New CWU Temp",
        CONF_UNIT_OF_MEASUREMENT: "°F",
        CONF_FORCE_UPDATE: True,
    }
