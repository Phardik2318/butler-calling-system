# 🛎️ Butler Calling System for Home Assistant

A professional, enterprise-grade butler calling system for residential and hospitality environments — fully integrated with Home Assistant.

## Features

- **Guest panel**: Simple touch interface per room (Housekeeping, Room Service, General, Emergency)
- **Staff mobile notifications**: Interactive Accept/Decline buttons via HA Companion App
- **Race-condition-safe**: First staff to accept locks the request
- **Supervisor dashboard**: Real-time visibility of all requests and staff
- **Timeout & escalation**: Auto-escalates pending requests after configurable timeout
- **Emergency priority**: Bypasses availability rules, notifies all staff
- **Zero YAML**: Full UI setup via config flow

---

## Installation

### Via HACS (Recommended)

1. Open HACS → Integrations → ⋮ → Custom Repositories
2. Add: `https://github.com/yourusername/butler-calling-system`  
   Category: `Integration`
3. Install **Butler Calling System**
4. Restart Home Assistant
5. Go to **Settings → Devices & Services → Add Integration** → search "Butler Calling"

### Manual

1. Copy `custom_components/butler_calling/` into your HA `custom_components/` folder
2. Restart Home Assistant
3. Add the integration via UI

---

## Setup Wizard

The config flow walks you through:

| Step | What you configure |
|------|--------------------|
| 1. Basic Info | System name, number of rooms, number of staff |
| 2. Rooms (×N) | Room number, name, type |
| 3. Staff (×N) | Name, ID, Companion App device ID, role |
| 4. Settings | Response timeout, auto-escalation |
| 5. Confirm | Review and submit |

### Finding Your Device ID

In the HA Companion App:  
**Settings → Companion App → Manage Sensors** — your device name is shown at the top.  
Use the lowercase version with underscores (e.g. `james_iphone_14`).

---

## HA Services

Use these in automations or the Developer Tools:

| Service | Description |
|---------|-------------|
| `butler_calling.create_request` | Create a new service request |
| `butler_calling.accept_request` | Accept a request (staff) |
| `butler_calling.decline_request` | Decline a request (staff) |
| `butler_calling.mark_arrived` | Mark staff as arrived |
| `butler_calling.complete_request` | Complete and close a request |
| `butler_calling.cancel_request` | Cancel a request (guest/supervisor) |
| `butler_calling.reset_room` | Force-reset a room (supervisor) |
| `butler_calling.force_assign` | Manually assign staff (supervisor) |
| `butler_calling.set_staff_available` | Staff check-in / check-out |

### Example: Room Panel Button → Create Request

```yaml
# automations.yaml
- alias: "Room 401 - Housekeeping Button"
  trigger:
    - platform: state
      entity_id: input_button.room_401_housekeeping
  action:
    - service: butler_calling.create_request
      data:
        room_number: "401"
        service_type: housekeeping
```

---

## Events Fired

Listen to these in automations:

| Event | Fired when |
|-------|-----------|
| `butler_calling_request_created` | New request submitted |
| `butler_calling_request_accepted` | Staff accepted a request |
| `butler_calling_request_arrived` | Staff arrived at room |
| `butler_calling_request_completed` | Request completed |
| `butler_calling_request_cancelled` | Request cancelled |
| `butler_calling_request_timeout` | Request exceeded timeout |
| `butler_calling_state_updated` | Any state change (for sensors) |

---

## Mobile Notification Setup

Ensure staff have the **Home Assistant Companion App** installed and logged in.

The system uses `notify.mobile_app_{device_id}` automatically. Interactive notification buttons work on both iOS and Android.

### iOS — Critical Alerts (Emergency)

In the Companion App:  
**Settings → Notifications → Critical Alerts** → Enable

### Android — Notification Channels

The integration sends to these channels:
- `butler_requests` — new requests (high importance)
- `butler_updates` — status updates (default importance)

---

## Request Lifecycle

```
[Room Available]
      ↓ Guest taps panel
[Request Created] → All available staff notified
      ↓ First staff accepts
[Request Accepted] → Assigned staff gets action buttons; others informed
      ↓ Staff taps "I've Arrived"
[Staff Arrived] → Room panel updates; guest notified via HA event
      ↓ Staff taps "Complete Task"
[Request Completed] → Room freed, staff available, archived to history
```

---

## Dashboard Setup

After setup, import the provided Lovelace dashboard templates from `dashboards/`:

- `supervisor_dashboard.yaml` — full overview (requests, staff, alerts)
- `staff_dashboard.yaml` — simplified mobile view
- `room_panel.yaml` — guest touch panel per room

---

## Architecture

```
custom_components/butler_calling/
├── __init__.py          # Entry point, service registration
├── manifest.json        # HACS manifest
├── config_flow.py       # Multi-step UI setup wizard
├── coordinator.py       # Core business logic & state machine
├── models.py            # Room, Staff, ServiceRequest dataclasses
├── const.py             # All constants
├── strings.json         # UI string keys
└── translations/
    └── en.json          # English UI strings
```

---

## Roadmap

- [ ] Sensor entities (active requests, available staff)
- [ ] Supervisor Lovelace dashboard card
- [ ] Room panel Lovelace card
- [ ] Reporting / history view
- [ ] Multi-property support
- [ ] Voice assistant integration

---

## License

MIT License
