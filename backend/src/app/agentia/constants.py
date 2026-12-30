GEMINI_MODEL = "gemini-3.1-flash-lite"
NO_STAFF_MSG = "Oops! You must be a staff member to use this feature."
DAILY_MESSAGE_LIMIT = 10
DAILY_MESSAGE_LIMIT_REACHED = "Oops! You've reached your daily message limit."

# Type mapping needed for tool validation
TYPE_MAPPING = {
    "STRING": str,
    "INTEGER": int,
    "NUMBER": (int, float),
    "BOOLEAN": bool,
    "OBJECT": dict,
}
