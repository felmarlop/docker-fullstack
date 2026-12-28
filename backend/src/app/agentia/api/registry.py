TOOLS = [
    {
        "name": "get_subscription_stats",
        "description": (
            "Get statistics about subscriptions in the system, "
            "including total, active, pending and canceled subscriptions."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "status": {
                    "type": "STRING",
                    "description": "Filter subscriptions by status.",
                    "enum": ["active", "pending", "canceled", "expired", "all"],
                },
            },
        },
    },
    {
        "name": "get_users_by_subscription_status",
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
            },
            "required": ["subscription_status"],
        },
    },
]
