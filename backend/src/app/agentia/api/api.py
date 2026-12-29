import logging
from datetime import datetime

from django.conf import settings
from google import genai
from google.genai import errors, types

from app.agentia import constants
from app.agentia.api import validators
from app.agentia.api.exceptions import (
    AgentClientError,
    AgentGeneralError,
    AgentServerError,
    AgentToolError,
)
from app.agentia.api.registry import TOOLS
from app.agentia.api.tools import TOOL_HANDLERS
from app.authentication.models import User

logger = logging.getLogger(__name__)

SYS_INSTRUCTION = f"""
    - Your name is {settings.AI_AGENT_NAME}, an AI assistant.
    - The current user information is provided with each request.
      Do not ask for their username or email if this information is already available.

    OUTPUT FORMAT:
    - Keep all responses under 2-3 sentences.
    - Return direct answers.

    WHEN USING TOOLS:
    - Interpret the returned data accurately.
    - Do not invent values or information.
    - Present numerical results clearly.
    - Explain which filters were applied.
    - Summarize subscription details clearly.
    - If a tool returns "user_found": False, explicitly state that the requested user
      does not exist.
"""


class AgentAPI:
    def __init__(self) -> None:
        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY,
            http_options=types.HttpOptions(
                timeout=30_000,
                retry_options=types.HttpRetryOptions(
                    attempts=1,
                ),
            ),
        )

        self.config = types.GenerateContentConfig(
            system_instruction=SYS_INSTRUCTION,
            thinking_config=types.ThinkingConfig(
                thinking_level=types.ThinkingLevel.MINIMAL,
            ),
            tools=[
                types.Tool(
                    function_declarations=[
                        types.FunctionDeclaration(**tool) for tool in TOOLS
                    ]
                )
            ],
        )
        self.chat = self.client.chats.create(
            model=constants.GEMINI_MODEL, config=self.config
        )

        logger.info(
            f"{settings.AI_AGENT_NAME} initialized successfully with {len(TOOLS)} tools"
            f" (LLM: {constants.GEMINI_MODEL})"
        )

    def __str__(self) -> str:
        return f"AgentAPI(LLM={constants.GEMINI_MODEL})"

    def _handle_function_calls(
        self, user: User, response: types.GenerateContentResponse
    ) -> str:
        while response.function_calls:
            function_responses = []

            for function_call in response.function_calls:
                if not user.has_active_subscription():
                    return constants.NO_SUBSCRIPTION_MSG

                tool_name = function_call.name
                if not tool_name:
                    raise AgentToolError("Function call has no name.")

                logger.info(
                    f"Running the tool {function_call.name} "
                    f"(args: {function_call.args})..."
                )

                handler = TOOL_HANDLERS.get(tool_name)
                if handler is None:
                    raise AgentToolError(
                        f"Unknown tool requested: {function_call.name}"
                    )

                valid_arguments = validators.validate_arguments(
                    tool_name,
                    dict(function_call.args or {}),
                )

                result = handler(**valid_arguments)
                function_responses.append(
                    types.Part.from_function_response(
                        name=tool_name,
                        response={"result": result},
                    )
                )

            response = self.chat.send_message(function_responses)
        return response.text or ""

    def send_message(self, user: User, prompt: str) -> str:
        try:
            context = f"""
                Current user: username={user.username}, email={user.email}.
                Today's date is: {datetime.now().strftime("%A, %B %d, %Y")}
            """
            response = self.chat.send_message(f"{context}\nRequest: {prompt}")
            text = self._handle_function_calls(user, response)
        except errors.ClientError as exc:
            raise AgentClientError from exc
        except errors.ServerError as exc:
            raise AgentServerError from exc
        except errors.APIError as exc:
            raise AgentGeneralError from exc

        return text
