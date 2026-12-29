GEMINI_MODEL = "gemini-3.1-flash-lite"
NO_SUBSCRIPTION_MSG = "Oops! You'll need an active subscription to use this feature."

# Type mapping needed for tool validation
TYPE_MAPPING = {
    "STRING": str,
    "INTEGER": int,
    "NUMBER": (int, float),
    "BOOLEAN": bool,
    "OBJECT": dict,
}

USER_NOT_FOUND = "not_found"
