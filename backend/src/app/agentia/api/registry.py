TOOLS = [
    {
        "name": "get_subscription_stats",
        "description": (
            "Get statistics about subscriptions in the system, "
            "including total, active, pending and canceled subscriptions. "
            "Optionally filter by username or email. It also includes a list of all "
            "available plans in the system and their details."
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
    {
        "name": "get_brand_stats",
        "description": (
            "Get statistics about brands in the system, "
            "including total number of brands and the number of products associated"
            "with each brand. "
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {},
        },
    },
    {
        "name": "get_product_stats",
        "description": (
            "Get statistics about products in the system, "
            "including total number of products available (stock). "
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {},
        },
    },
    {
        "name": "get_supplier_stats",
        "description": (
            "Get statistics about suppliers in the system, "
            "including total number of suppliers and the number of products that they "
            "supply. "
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {},
        },
    },
]
