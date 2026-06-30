"""The Attribute Sensor Helper integration."""
from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Attribute Sensor Helper from a config entry."""
    _LOGGER.debug("Setting up config entry %s", entry.entry_id)

    # Forward entry setups to sensor platform
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Register an update listener to reload the integration when options are updated
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    _LOGGER.debug("Unloading config entry %s", entry.entry_id)
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry."""
    _LOGGER.debug("Reloading config entry %s due to option changes", entry.entry_id)
    await hass.config_entries.async_reload(entry.entry_id)
