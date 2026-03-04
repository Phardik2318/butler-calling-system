"""Butler Calling System — Home Assistant Custom Integration."""
from __future__ import annotations

import logging

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv

from .const import (
    DOMAIN,
    PLATFORMS,
    SERVICE_CREATE_REQUEST,
    SERVICE_ACCEPT_REQUEST,
    SERVICE_DECLINE_REQUEST,
    SERVICE_MARK_ARRIVED,
    SERVICE_COMPLETE_REQUEST,
    SERVICE_CANCEL_REQUEST,
    SERVICE_RESET_ROOM,
    SERVICE_FORCE_ASSIGN,
    SERVICE_SET_STAFF_AVAILABLE,
    SERVICE_TYPES,
)
from .coordinator import ButlerCoordinator

_LOGGER = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────────────────
# Service call schemas
# ──────────────────────────────────────────────────────────────────────────────

CREATE_REQUEST_SCHEMA = vol.Schema({
    vol.Required("room_number"): cv.string,
    vol.Required("service_type"): vol.In(SERVICE_TYPES),
})

ACCEPT_SCHEMA = vol.Schema({
    vol.Required("request_id"): cv.string,
    vol.Required("staff_id"): cv.string,
})

STAFF_REQUEST_SCHEMA = vol.Schema({
    vol.Required("request_id"): cv.string,
    vol.Required("staff_id"): cv.string,
})

ROOM_SCHEMA = vol.Schema({
    vol.Required("room_number"): cv.string,
})

FORCE_ASSIGN_SCHEMA = vol.Schema({
    vol.Required("request_id"): cv.string,
    vol.Required("staff_id"): cv.string,
})

STAFF_AVAIL_SCHEMA = vol.Schema({
    vol.Required("staff_id"): cv.string,
    vol.Required("available"): cv.boolean,
})


# ──────────────────────────────────────────────────────────────────────────────
# Setup / Teardown
# ──────────────────────────────────────────────────────────────────────────────

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Butler Calling System from a config entry."""
    coordinator = ButlerCoordinator(hass, entry.data)

    if not await coordinator.async_setup():
        _LOGGER.error("Butler Coordinator failed to initialize")
        return False

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    # Register all HA services
    _register_services(hass, coordinator)

    _LOGGER.info(
        "Butler Calling System '%s' loaded — %d rooms, %d staff",
        entry.data.get("name", DOMAIN),
        len(coordinator.rooms),
        len(coordinator.staff),
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    coordinator: ButlerCoordinator = hass.data[DOMAIN].pop(entry.entry_id)
    await coordinator.async_teardown()

    # Remove services if no more entries
    if not hass.data[DOMAIN]:
        for service in [
            SERVICE_CREATE_REQUEST,
            SERVICE_ACCEPT_REQUEST,
            SERVICE_DECLINE_REQUEST,
            SERVICE_MARK_ARRIVED,
            SERVICE_COMPLETE_REQUEST,
            SERVICE_CANCEL_REQUEST,
            SERVICE_RESET_ROOM,
            SERVICE_FORCE_ASSIGN,
            SERVICE_SET_STAFF_AVAILABLE,
        ]:
            hass.services.async_remove(DOMAIN, service)

    return True


# ──────────────────────────────────────────────────────────────────────────────
# Service Registration
# ──────────────────────────────────────────────────────────────────────────────

def _register_services(hass: HomeAssistant, coordinator: ButlerCoordinator) -> None:
    """Register all HA services exposed by this integration."""

    async def handle_create_request(call: ServiceCall) -> None:
        """butler_calling.create_request — called from room panel automations."""
        result = await coordinator.async_create_request(
            room_number=call.data["room_number"],
            service_type=call.data["service_type"],
        )
        if result is None:
            _LOGGER.warning(
                "Could not create request for room %s", call.data["room_number"]
            )

    async def handle_accept_request(call: ServiceCall) -> None:
        """butler_calling.accept_request — can be called from automations."""
        await coordinator.async_accept_request(
            request_id=call.data["request_id"],
            staff_id=call.data["staff_id"],
        )

    async def handle_decline_request(call: ServiceCall) -> None:
        """butler_calling.decline_request."""
        await coordinator.async_decline_request(
            request_id=call.data["request_id"],
            staff_id=call.data["staff_id"],
        )

    async def handle_mark_arrived(call: ServiceCall) -> None:
        """butler_calling.mark_arrived."""
        await coordinator.async_mark_arrived(
            request_id=call.data["request_id"],
            staff_id=call.data["staff_id"],
        )

    async def handle_complete_request(call: ServiceCall) -> None:
        """butler_calling.complete_request."""
        await coordinator.async_complete_request(
            request_id=call.data["request_id"],
            staff_id=call.data["staff_id"],
        )

    async def handle_cancel_request(call: ServiceCall) -> None:
        """butler_calling.cancel_request — guest cancels from room panel."""
        await coordinator.async_cancel_request(
            request_id=call.data["request_id"],
        )

    async def handle_reset_room(call: ServiceCall) -> None:
        """butler_calling.reset_room — supervisor override."""
        await coordinator.async_reset_room(
            room_number=call.data["room_number"],
        )

    async def handle_force_assign(call: ServiceCall) -> None:
        """butler_calling.force_assign — supervisor manually assigns a staff member."""
        req = coordinator.active_requests.get(call.data["request_id"])
        if not req:
            _LOGGER.error("force_assign: request %s not found", call.data["request_id"])
            return
        # Force-accept bypasses the lock (supervisor privilege)
        staff_id = call.data["staff_id"]
        req.assigned_staff_id = staff_id
        staff = coordinator.staff.get(staff_id)
        if staff:
            req.assigned_staff_name = staff.staff_name
            staff.is_available = False
            staff.current_request_id = req.request_id
            from .const import REQUEST_STATE_ACCEPTED
            from datetime import datetime
            req.state = REQUEST_STATE_ACCEPTED
            req.accepted_at = datetime.now()
            await coordinator._async_notify_staff_accepted(req, staff)

    async def handle_set_staff_available(call: ServiceCall) -> None:
        """butler_calling.set_staff_available — check in/out staff."""
        await coordinator.async_set_staff_availability(
            staff_id=call.data["staff_id"],
            available=call.data["available"],
        )

    hass.services.async_register(
        DOMAIN, SERVICE_CREATE_REQUEST, handle_create_request, CREATE_REQUEST_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_ACCEPT_REQUEST, handle_accept_request, ACCEPT_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_DECLINE_REQUEST, handle_decline_request, STAFF_REQUEST_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_MARK_ARRIVED, handle_mark_arrived, STAFF_REQUEST_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_COMPLETE_REQUEST, handle_complete_request, STAFF_REQUEST_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_CANCEL_REQUEST, handle_cancel_request,
        vol.Schema({vol.Required("request_id"): cv.string})
    )
    hass.services.async_register(
        DOMAIN, SERVICE_RESET_ROOM, handle_reset_room, ROOM_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_FORCE_ASSIGN, handle_force_assign, FORCE_ASSIGN_SCHEMA
    )
    hass.services.async_register(
        DOMAIN, SERVICE_SET_STAFF_AVAILABLE, handle_set_staff_available, STAFF_AVAIL_SCHEMA
    )
