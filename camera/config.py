"""
CrowdGuard Configuration
------------------------
Modify these values to tune the system.
"""

# -------------------------
# Hall Configuration
# -------------------------

HALL_AREA = 50.0          # square meters
MAX_CAPACITY = 50         # maximum people

# -------------------------
# MQTT
# -------------------------

MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC = "crowd/data"

# -------------------------
# Risk Weights
# -------------------------

DENSITY_WEIGHT = 0.40
MOVEMENT_WEIGHT = 0.30
GROWTH_WEIGHT = 0.20
OCCUPANCY_WEIGHT = 0.10

# -------------------------
# Movement Thresholds
# (pixels/frame)
# -------------------------

CALM_THRESHOLD = 5
WALKING_THRESHOLD = 15
FAST_THRESHOLD = 30

# -------------------------
# Density Thresholds
# (persons / sq.m)
# -------------------------

SAFE_DENSITY = 0.20
MODERATE_DENSITY = 0.40
HIGH_DENSITY = 0.70

# -------------------------
# Dashboard Update Rate
# -------------------------

PUBLISH_INTERVAL = 1.0