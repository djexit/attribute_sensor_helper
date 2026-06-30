"""Sensor platform for Attribute Sensor Helper."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_NAME
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event

from .const import (
    CONF_ATTRIBUTE,
    CONF_DEVICE_CLASS,
    CONF_FORCE_UPDATE,
    CONF_ICON,
    CONF_MULTIPLIER,
    CONF_ROUND_PRECISION,
    CONF_SOURCE_ENTITY,
    CONF_STATE_CLASS,
    CONF_UNIT_OF_MEASUREMENT,
)


_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Attribute Sensor Helper sensor platform."""
    _LOGGER.debug("Setting up sensor entity for config entry %s", entry.entry_id)
    async_add_entities([AttributeSensor(entry)])


class AttributeSensor(SensorEntity):
    """Representation of an Attribute Sensor."""

    _attr_should_poll = False
    _attr_has_entity_name = False

    def __init__(self, entry: ConfigEntry) -> None:
        """Initialize the sensor."""
        self.entry = entry
        self._source_entity = entry.data[CONF_SOURCE_ENTITY]
        self._attribute = entry.data[CONF_ATTRIBUTE]

        options = entry.options
        self._attr_name = options.get(CONF_NAME, entry.title)
        self._attr_native_unit_of_measurement = options.get(CONF_UNIT_OF_MEASUREMENT)
        self._attr_device_class = options.get(CONF_DEVICE_CLASS)
        self._attr_state_class = options.get(CONF_STATE_CLASS)
        self._attr_icon = options.get(CONF_ICON)
        self._attr_force_update = options.get(CONF_FORCE_UPDATE, False)

        # Multiplier and precision parsing
        self._multiplier = options.get(CONF_MULTIPLIER)
        if self._multiplier is not None:
            self._multiplier = float(self._multiplier)

        self._round_precision = options.get(CONF_ROUND_PRECISION)
        if self._round_precision is not None:
            self._round_precision = int(self._round_precision)

        self._attr_unique_id = entry.entry_id
        self._value: Any = None
        self._attr_available = False

    async def async_added_to_hass(self) -> None:
        """Handle entity which will be added."""
        await super().async_added_to_hass()

        @callback
        def async_source_entity_changed(event: Event) -> None:
            """Handle source entity state changes."""
            self._update_state()
            self.async_write_ha_state()

        # Track state changes of the source entity
        self.async_on_remove(
            async_track_state_change_event(
                self.hass, [self._source_entity], async_source_entity_changed
            )
        )

        # Run initial state update
        self._update_state()

    @property
    def native_value(self) -> Any:
        """Return the state of the sensor."""
        return self._value

    @property
    def available(self) -> bool:
        """Return True if entity is available."""
        return self._attr_available

    def _update_state(self) -> None:
        """Query the source entity and update the sensor state."""
        state = self.hass.states.get(self._source_entity)
        if not state:
            _LOGGER.debug(
                "Source entity %s not found, setting sensor to unavailable",
                self._source_entity,
            )
            self._attr_available = False
            self._value = None
            return

        if self._attribute not in state.attributes:
            _LOGGER.debug(
                "Attribute %s not found on source entity %s, setting sensor to unavailable",
                self._attribute,
                self._source_entity,
            )
            self._attr_available = False
            self._value = None
            return

        self._attr_available = True
        raw_val = state.attributes[self._attribute]
        self._value = self._convert_value(raw_val)

    def _convert_value(self, val: Any) -> Any:
        """Convert value based on type and configuration."""
        if val is None:
            return None

        # Check if state_class or device_class indicates a numeric measurement,
        # or if multiplier/precision are set.
        # Standard numeric device classes typically exclude timestamp, date, enum, etc.
        is_numeric = (
            self._multiplier is not None
            or self._round_precision is not None
            or self._attr_state_class is not None
            or (self._attr_device_class not in (None, "timestamp", "date", "enum"))
        )

        # Handle boolean conversion
        if isinstance(val, bool):
            if is_numeric:
                val = 1.0 if val else 0.0
            else:
                return val

        # Handle numeric conversion if expected or if already a number
        if is_numeric or isinstance(val, (int, float)):
            try:
                num_val = float(val)

                # Apply multiplier
                if self._multiplier is not None:
                    num_val *= self._multiplier

                # Apply round precision
                if self._round_precision is not None:
                    num_val = round(num_val, self._round_precision)
                    if self._round_precision == 0:
                        num_val = int(num_val)
                elif num_val.is_integer():
                    num_val = int(num_val)

                return num_val
            except (ValueError, TypeError):
                if is_numeric:
                    _LOGGER.warning(
                        "Could not convert attribute %s value '%s' to number",
                        self._attribute,
                        val,
                    )
                    return None

        # Fallback: check if the value is a string that can be parsed as a float/int
        if isinstance(val, str):
            try:
                f_val = float(val)
                if f_val.is_integer():
                    return int(f_val)
                return f_val
            except ValueError:
                pass

        return val
