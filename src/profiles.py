
# Shared ranking weights for all traveler profiles.

PROFILE_WEIGHTS = {
    "Budget Traveler": {
        "price": 0.60,
        "duration": 0.20,
        "time": 0.10,
        "flexibility": 0.10,
    },
    "Business Traveler": {
        "price": 0.10,
        "duration": 0.40,
        "time": 0.35,
        "flexibility": 0.15,
    },
    "Flexible Traveler": {
        "price": 0.15,
        "duration": 0.15,
        "time": 0.15,
        "flexibility": 0.55,
    },
}
