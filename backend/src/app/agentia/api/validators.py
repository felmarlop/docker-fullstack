from typing import Any

from django.utils import timezone

from app.agentia import constants
from app.agentia.api.exceptions import AgentToolError
from app.agentia.api.registry import TOOLS
from app.agentia.models import conversation
from app.agentia.models.choices import MessageRole
from app.authentication.models import User


def validate_arguments(
    tool_name: str,
    arguments: dict[str, Any],
) -> dict[str, Any]:
    tool = next((tool for tool in TOOLS if tool["name"] == tool_name), None)
    if tool is None:
        raise AgentToolError(f"Unknown tool: {tool_name}")

    if not isinstance(arguments, dict):
        raise AgentToolError(
            f"Invalid arguments for tool {tool_name}: expected an object."
        )

    parameters = tool["parameters"]
    properties = parameters.get("properties", {})
    required = parameters.get("required", [])

    missing_arguments = [name for name in required if name not in arguments]
    if missing_arguments:
        raise AgentToolError(
            f"Missing required arguments for {tool_name}: "
            f"{', '.join(missing_arguments)}"
        )

    unexpected_arguments = [name for name in arguments if name not in properties]
    if unexpected_arguments:
        raise AgentToolError(
            f"Unexpected arguments for {tool_name}: {', '.join(unexpected_arguments)}"
        )

    for name, value in arguments.items():
        definition = properties[name]
        expected_type = constants.TYPE_MAPPING.get(definition["type"])
        if expected_type is None:
            raise AgentToolError(f"Unsupported parameter type for {tool_name}.{name}")

        if not isinstance(value, expected_type) or (
            definition["type"] in ("INTEGER", "NUMBER") and isinstance(value, bool)
        ):
            raise AgentToolError(
                f"Invalid type for {tool_name}.{name}: expected {definition['type']}."
            )

        allowed_values = definition.get("enum")
        if allowed_values is not None and value not in allowed_values:
            raise AgentToolError(f"Invalid value for {tool_name}.{name}: {value}.")

    return arguments


def validate_subscription(user: User) -> bool:
    if user.is_staff or user.has_active_subscription():
        return True

    user_messages = conversation.Message.objects.filter(
        conversation__user=user,
        role=MessageRole.USER,
        created_at__date=timezone.localdate(),
    )
    return user_messages.count() <= constants.DAILY_MESSAGE_LIMIT
