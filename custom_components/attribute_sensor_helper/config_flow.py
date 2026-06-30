"""Config flow for Attribute Sensor Helper integration."""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass
from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers import selector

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
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)


class AttributeSensorHelperConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Attribute Sensor Helper."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the config flow."""
        self._source_entity: str | None = None

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Handle the initial step where the user selects the source entity."""
        if user_input is not None:
            self._source_entity = user_input[CONF_SOURCE_ENTITY]
            return await self.async_step_attribute()

        # Schema for entity selection step
        schema = vol.Schema(
            {
                vol.Required(CONF_SOURCE_ENTITY): selector.EntitySelector(),
            }
        )

        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_attribute(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Handle the second step where the user selects the attribute and configures sensor properties."""
        errors: dict[str, str] = {}

        if user_input is not None:
            # We construct entry title based on entity and attribute
            state = self.hass.states.get(self._source_entity)
            friendly_name = state.name if state else self._source_entity
            title = user_input.get(CONF_NAME) or f"{friendly_name} {user_input[CONF_ATTRIBUTE]}"

            return self.async_create_entry(
                title=title,
                data={
                    CONF_SOURCE_ENTITY: self._source_entity,
                    CONF_ATTRIBUTE: user_input[CONF_ATTRIBUTE],
                },
                options={
                    CONF_NAME: user_input.get(CONF_NAME) or title,
                    CONF_UNIT_OF_MEASUREMENT: user_input.get(CONF_UNIT_OF_MEASUREMENT),
                    CONF_DEVICE_CLASS: user_input.get(CONF_DEVICE_CLASS),
                    CONF_STATE_CLASS: user_input.get(CONF_STATE_CLASS),
                    CONF_ICON: user_input.get(CONF_ICON),
                    CONF_MULTIPLIER: user_input.get(CONF_MULTIPLIER),
                    CONF_ROUND_PRECISION: user_input.get(CONF_ROUND_PRECISION),
                    CONF_FORCE_UPDATE: user_input.get(CONF_FORCE_UPDATE, False),
                },
            )

        # Generate default name based on the selected entity
        state = self.hass.states.get(self._source_entity)
        friendly_name = state.name if state else self._source_entity
        default_name = f"{friendly_name} Attribute"

        # Fetch valid device and state classes
        device_classes = sorted([cls.value for cls in SensorDeviceClass])
        state_classes = sorted([cls.value for cls in SensorStateClass])

        # Step 2 Schema
        schema_dict = {
            vol.Required(CONF_ATTRIBUTE): selector.AttributeSelector(
                selector.AttributeSelectorConfig(entity_id=self._source_entity)
            ),
            vol.Optional(CONF_NAME, default=default_name): selector.TextSelector(),
            vol.Optional(CONF_UNIT_OF_MEASUREMENT): selector.TextSelector(),
            vol.Optional(CONF_DEVICE_CLASS): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=device_classes,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            vol.Optional(CONF_STATE_CLASS): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=state_classes,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            vol.Optional(CONF_ICON): selector.IconSelector(),
            vol.Optional(CONF_MULTIPLIER): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=0.000001,
                    max=1000000.0,
                    step="any",
                    mode=selector.NumberSelectorMode.BOX,
                )
            ),
            vol.Optional(CONF_ROUND_PRECISION): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=0,
                    max=10,
                    step=1,
                    mode=selector.NumberSelectorMode.BOX,
                )
            ),
            vol.Optional(CONF_FORCE_UPDATE, default=False): selector.BooleanSelector(),
        }

        return self.async_show_form(
            step_id="attribute",
            data_schema=vol.Schema(schema_dict),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        """Create the options flow."""
        return AttributeSensorHelperOptionsFlowHandler()


class AttributeSensorHelperOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options flow for Attribute Sensor Helper."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        options = self.config_entry.options
        device_classes = sorted([cls.value for cls in SensorDeviceClass])
        state_classes = sorted([cls.value for cls in SensorStateClass])

        # Helper to construct vol schemas with defaults safely
        def get_schema_value(key: str, default_selector: Any, default_val: Any = None) -> tuple[Any, Any]:
            val = options.get(key, default_val)
            if val is not None:
                return vol.Optional(key, default=val), default_selector
            return vol.Optional(key), default_selector

        schema_dict = {}
        
        # Name is required
        schema_dict[vol.Required(CONF_NAME, default=options.get(CONF_NAME, self.config_entry.title))] = selector.TextSelector()

        # Optional fields with dynamic defaults
        k, s = get_schema_value(CONF_UNIT_OF_MEASUREMENT, selector.TextSelector())
        schema_dict[k] = s

        k, s = get_schema_value(
            CONF_DEVICE_CLASS,
            selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=device_classes,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
        )
        schema_dict[k] = s

        k, s = get_schema_value(
            CONF_STATE_CLASS,
            selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=state_classes,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
        )
        schema_dict[k] = s

        k, s = get_schema_value(CONF_ICON, selector.IconSelector())
        schema_dict[k] = s

        k, s = get_schema_value(
            CONF_MULTIPLIER,
            selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=0.000001,
                    max=1000000.0,
                    step="any",
                    mode=selector.NumberSelectorMode.BOX,
                )
            ),
        )
        schema_dict[k] = s

        k, s = get_schema_value(
            CONF_ROUND_PRECISION,
            selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=0,
                    max=10,
                    step=1,
                    mode=selector.NumberSelectorMode.BOX,
                )
            ),
        )
        schema_dict[k] = s

        schema_dict[vol.Optional(CONF_FORCE_UPDATE, default=options.get(CONF_FORCE_UPDATE, False))] = selector.BooleanSelector()

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(schema_dict),
        )
