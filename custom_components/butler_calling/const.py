"""Constants for the Butler Calling System integration."""

DOMAIN = "butler_calling"
PLATFORMS = []

# Config keys
CONF_ROOMS = "rooms"
CONF_STAFF = "staff"
CONF_SETTINGS = "settings"

# Room keys
CONF_ROOM_NUMBER = "room_number"
CONF_ROOM_NAME = "room_name"
CONF_ROOM_TYPE = "room_type"

# Staff keys
CONF_STAFF_NAME = "staff_name"
CONF_STAFF_ID = "staff_id"
CONF_STAFF_DEVICE_ID = "staff_device_id"
CONF_STAFF_ROLE = "staff_role"

# Settings keys
CONF_RESPONSE_TIMEOUT = "response_timeout"
CONF_AUTO_ESCALATE = "auto_escalate"
CONF_EMERGENCY_PRIORITY = "emergency_priority"

# Request states
REQUEST_STATE_PENDING = "pending"
REQUEST_STATE_ACCEPTED = "accepted"
REQUEST_STATE_ARRIVED = "arrived"
REQUEST_STATE_COMPLETED = "completed"
REQUEST_STATE_CANCELLED = "cancelled"
REQUEST_STATE_TIMEOUT = "timeout"

# Service types
SERVICE_HOUSEKEEPING = "housekeeping"
SERVICE_ROOM_SERVICE = "room_service"
SERVICE_GENERAL = "general_assistance"
SERVICE_EMERGENCY = "emergency"

SERVICE_TYPES = [
    SERVICE_HOUSEKEEPING,
    SERVICE_ROOM_SERVICE,
    SERVICE_GENERAL,
    SERVICE_EMERGENCY,
]

SERVICE_TYPE_LABELS = {
    SERVICE_HOUSEKEEPING: "🧹 Housekeeping",
    SERVICE_ROOM_SERVICE: "🍽️ Room Service",
    SERVICE_GENERAL: "🛎️ General Assistance",
    SERVICE_EMERGENCY: "🚨 Emergency",
}

# Room types
ROOM_TYPE_BEDROOM = "bedroom"
ROOM_TYPE_LIVING = "living_room"
ROOM_TYPE_BATHROOM = "bathroom"
ROOM_TYPE_SUITE = "suite"

ROOM_TYPES = [
    ROOM_TYPE_BEDROOM,
    ROOM_TYPE_LIVING,
    ROOM_TYPE_BATHROOM,
    ROOM_TYPE_SUITE,
]

# Notification priorities
PRIORITY_NORMAL = "normal"
PRIORITY_HIGH = "high"
PRIORITY_CRITICAL = "critical"

# HA service calls
HA_SERVICE_NOTIFY = "notify"

# Events fired by this integration
EVENT_REQUEST_CREATED = f"{DOMAIN}_request_created"
EVENT_REQUEST_ACCEPTED = f"{DOMAIN}_request_accepted"
EVENT_REQUEST_ARRIVED = f"{DOMAIN}_request_arrived"
EVENT_REQUEST_COMPLETED = f"{DOMAIN}_request_completed"
EVENT_REQUEST_CANCELLED = f"{DOMAIN}_request_cancelled"
EVENT_REQUEST_TIMEOUT = f"{DOMAIN}_request_timeout"
EVENT_REQUEST_ESCALATED = f"{DOMAIN}_request_escalated"

# HA services exposed by this integration
SERVICE_CREATE_REQUEST = "create_request"
SERVICE_ACCEPT_REQUEST = "accept_request"
SERVICE_DECLINE_REQUEST = "decline_request"
SERVICE_MARK_ARRIVED = "mark_arrived"
SERVICE_COMPLETE_REQUEST = "complete_request"
SERVICE_CANCEL_REQUEST = "cancel_request"
SERVICE_RESET_ROOM = "reset_room"
SERVICE_FORCE_ASSIGN = "force_assign"
SERVICE_SET_STAFF_AVAILABLE = "set_staff_available"

# Sensor/entity IDs
SENSOR_ACTIVE_REQUESTS = "active_requests_count"
SENSOR_AVAILABLE_STAFF = "available_staff_count"
SENSOR_PENDING_REQUESTS = "pending_requests_count"

# Storage
STORAGE_KEY = f"{DOMAIN}_data"
STORAGE_VERSION = 1

# Defaults
DEFAULT_RESPONSE_TIMEOUT = 5  # minutes
DEFAULT_MAX_ROOMS = 100
DEFAULT_MAX_STAFF = 50

# Notification action identifiers
ACTION_ACCEPT = "butler_accept"
ACTION_DECLINE = "butler_decline"
ACTION_ARRIVED = "butler_arrived"
ACTION_COMPLETE = "butler_complete"
