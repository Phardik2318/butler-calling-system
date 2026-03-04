"""Config Flow for Butler Calling System — full UI setup, no YAML required."""
from __future__ import annotations

import logging
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult

from .const import (
    DOMAIN,
    CONF_ROOMS,
    CONF_STAFF,
    CONF_SETTINGS,
    CONF_ROOM_NUMBER,
    CONF_ROOM_NAME,
    CONF_ROOM_TYPE,
    CONF_STAFF_NAME,
    CONF_STAFF_ID,
    CONF_STAFF_DEVICE_ID,
    CONF_STAFF_ROLE,
    CONF_RESPONSE_TIMEOUT,
    CONF_AUTO_ESCALATE,
    CONF_EMERGENCY_PRIORITY,
    ROOM_TYPES,
    DEFAULT_RESPONSE_TIMEOUT,
)

_LOGGER = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────────────────
# Step schemas
# ──────────────────────────────────────────────────────────────────────────────

STEP_INIT_SCHEMA = vol.Schema({
    vol.Required("name", default="Butler Calling System"): str,
    vol.Required("num_rooms", default=1): vol.All(int, vol.Range(min=1, max=100)),
    vol.Required("num_staff", default=1): vol.All(int, vol.Range(min=1, max=50)),
})

SETTINGS_SCHEMA = vol.Schema({
    vol.Required(CONF_RESPONSE_TIMEOUT, default=DEFAULT_RESPONSE_TIMEOUT): vol.All(
        int, vol.Range(min=1, max=15)
    ),
    vol.Required(CONF_AUTO_ESCALATE, default=True): bool,
    vol.Required(CONF_EMERGENCY_PRIORITY, default=True): bool,
})


def room_schema(index: int) -> vol.Schema:
    return vol.Schema({
        vol.Required(CONF_ROOM_NUMBER, default=str(100 + index)): str,
        vol.Required(CONF_ROOM_NAME, default=f"Room {100 + index}"): str,
        vol.Optional(CONF_ROOM_TYPE, default="bedroom"): vol.In(ROOM_TYPES),
    })


def staff_schema(index: int) -> vol.Schema:
    return vol.Schema({
        vol.Required(CONF_STAFF_NAME, default=f"Staff {index + 1}"): str,
        vol.Required(CONF_STAFF_ID, default=f"staff_{index + 1}"): str,
        vol.Required(CONF_STAFF_DEVICE_ID, default=""): str,
        vol.Optional(CONF_STAFF_ROLE, default="butler"): str,
    })


# ──────────────────────────────────────────────────────────────────────────────
# Config Flow
# ──────────────────────────────────────────────────────────────────────────────

class ButlerCallingConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """
    Multi-step config flow:

    1. init        — system name + counts
    2. room_N      — configure each room (looped)
    3. staff_N     — configure each staff member (looped)
    4. settings    — timeouts, escalation, etc.
    5. confirm     — summary + create entry
    """

    VERSION = 1

    def __init__(self) -> None:
        self._data: dict = {}
        self._rooms: list[dict] = []
        self._staff: list[dict] = []
        self._num_rooms: int = 0
        self._num_staff: int = 0
        self._current_room: int = 0
        self._current_staff: int = 0

    # Step 1: Basic Info
    async def async_step_user(self, user_input=None) -> FlowResult:
        errors = {}
        if user_input is not None:
            self._data["name"] = user_input["name"]
            self._num_rooms = user_input["num_rooms"]
            self._num_staff = user_input["num_staff"]
            self._current_room = 0
            return await self.async_step_room()

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_INIT_SCHEMA,
            errors=errors,
            description_placeholders={
                "info": "Set up your Butler Calling System. You'll configure each room and staff member next."
            },
        )

    # Step 2: Rooms (looped)
    async def async_step_room(self, user_input=None) -> FlowResult:
        if user_input is not None:
            self._rooms.append(user_input)
            self._current_room += 1

        if self._current_room >= self._num_rooms:
            self._current_staff = 0
            return await self.async_step_staff()

        idx = self._current_room
        return self.async_show_form(
            step_id="room",
            data_schema=room_schema(idx),
            description_placeholders={
                "current": str(idx + 1),
                "total": str(self._num_rooms),
            },
        )

    # Step 3: Staff (looped)
    async def async_step_staff(self, user_input=None) -> FlowResult:
        if user_input is not None:
            self._staff.append(user_input)
            self._current_staff += 1

        if self._current_staff >= self._num_staff:
            return await self.async_step_settings()

        idx = self._current_staff
        return self.async_show_form(
            step_id="staff",
            data_schema=staff_schema(idx),
            description_placeholders={
                "current": str(idx + 1),
                "total": str(self._num_staff),
                "hint": (
                    "Device ID comes from the Home Assistant Companion App. "
                    "Go to App Settings → Manage Sensors to find your device name."
                ),
            },
        )

    # Step 4: Settings
    async def async_step_settings(self, user_input=None) -> FlowResult:
        if user_input is not None:
            self._data[CONF_SETTINGS] = user_input
            return await self.async_step_confirm()

        return self.async_show_form(
            step_id="settings",
            data_schema=SETTINGS_SCHEMA,
        )

    # Step 5: Confirm
    async def async_step_confirm(self, user_input=None) -> FlowResult:
        if user_input is not None:
            return self.async_create_entry(
                title=self._data["name"],
                data={
                    "name": self._data["name"],
                    CONF_ROOMS: self._rooms,
                    CONF_STAFF: self._staff,
                    CONF_SETTINGS: self._data.get(CONF_SETTINGS, {}),
                },
            )

        room_summary = ", ".join(
            f"{r[CONF_ROOM_NUMBER]} ({r[CONF_ROOM_NAME]})" for r in self._rooms
        )
        staff_summary = ", ".join(s[CONF_STAFF_NAME] for s in self._staff)

        return self.async_show_form(
            step_id="confirm",
            data_schema=vol.Schema({}),
            description_placeholders={
                "name": self._data["name"],
                "rooms": room_summary,
                "staff": staff_summary,
                "timeout": str(
                    self._data.get(CONF_SETTINGS, {}).get(
                        CONF_RESPONSE_TIMEOUT, DEFAULT_RESPONSE_TIMEOUT
                    )
                ),
            },
        )

    # ──────────────────────────────────────────────────────────────────────────
    # Options Flow (edit after setup)
    # ──────────────────────────────────────────────────────────────────────────
    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return ButlerOptionsFlow(config_entry)


class ButlerOptionsFlow(config_entries.OptionsFlow):
    """
    Options flow for editing settings post-setup.
    Allows changing timeouts and escalation without re-adding all rooms/staff.
    """

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        self._config_entry = config_entry

    async def async_step_init(self, user_input=None) -> FlowResult:
        current_settings = self._config_entry.data.get(CONF_SETTINGS, {})

        if user_input is not None:
            new_data = dict(self._config_entry.data)
            new_data[CONF_SETTINGS] = user_input
            self.hass.config_entries.async_update_entry(
                self._config_entry, data=new_data
            )
            return self.async_create_entry(title="", data={})

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Required(
                    CONF_RESPONSE_TIMEOUT,
                    default=current_settings.get(CONF_RESPONSE_TIMEOUT, DEFAULT_RESPONSE_TIMEOUT),
                ): vol.All(int, vol.Range(min=1, max=15)),
                vol.Required(
                    CONF_AUTO_ESCALATE,
                    default=current_settings.get(CONF_AUTO_ESCALATE, True),
                ): bool,
                vol.Required(
                    CONF_EMERGENCY_PRIORITY,
                    default=current_settings.get(CONF_EMERGENCY_PRIORITY, True),
                ): bool,
            }),
        )
