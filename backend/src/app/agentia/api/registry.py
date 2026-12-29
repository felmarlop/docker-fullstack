TOOLS = [
    {
        "name": "get_subscription_stats",
        "description": (
            "Get statistics about subscriptions in the system, "
            "including total, active, pending and canceled subscriptions. "
            "Optionally filter by username or email."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "status": {
                    "type": "STRING",
                    "description": "Filter subscriptions by status.",
                    "enum": ["active", "pending", "canceled", "expired", "all"],
                },
                "username": {
                    "type": "STRING",
                    "description": (
                        "Optional username or email to filter subscriptions "
                        "belonging to a specific user."
                    ),
                },
            },
        },
    },
    {
        "name": "get_user_stats",
        "description": (
            "Retrieve users filtered by their subscription status. "
            "Use this tool when the user asks which users have an active "
            "subscription (bought and paid), which users have no subscription, or asks "
            "for all users."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "subscription_status": {
                    "type": "STRING",
                    "description": "Subscription filter to apply.",
                    "enum": [
                        "active",
                        "pending",
                        "canceled",
                        "expired",
                        "no_active",
                        "never_subscribed",
                        "all",
                    ],
                },
                "username": {
                    "type": "STRING",
                    "description": (
                        "Optional username or email to retrieve a specific user"
                    ),
                },
            },
            "required": ["subscription_status"],
        },
    },
]
