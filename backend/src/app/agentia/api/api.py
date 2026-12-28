import logging
from datetime import datetime

from django.conf import settings
from google import genai
from google.genai import errors, types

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
current_date = datetime.now().strftime("%A, %B %d, %Y")

GEMINI_MODEL = "gemini-3.1-flash-lite"
SYS_INSTRUCTION = (
    f"Your name is {settings.AI_AGENT_NAME}, an AI assitant. "
    f"Today's date is {current_date}. "
    f"OUTPUT FORMAT: Keep all responses under 2-3 sentences. Return direct answers."
)
NO_SUBSCRIPTION_MSG = "Oops! You'll need an active subscription to use this feature."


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
        self.chat = self._initialize_chat()

        logger.info(
            f"{settings.AI_AGENT_NAME} initialized successfully with {len(TOOLS)} tools"
            f" (LLM: {GEMINI_MODEL})"
        )

    def __str__(self) -> str:
        return f"AgentAPI(LLM={GEMINI_MODEL})"

    def _initialize_chat(self) -> genai.chats.Chat:
        return self.client.chats.create(model=GEMINI_MODEL, config=self.config)

    def send_message(self, user: User, prompt: str) -> str:
        try:
            response = self.chat.send_message(prompt)
            while response.function_calls:
                function_responses = []

                for function_call in response.function_calls:
                    if not user.has_active_subscription():
                        return NO_SUBSCRIPTION_MSG

                    logger.info(
                        f"Running the tool {function_call.name} "
                        f"(args: {function_call.args})..."
                    )

                    handler = TOOL_HANDLERS.get(function_call.name)
                    if handler is None:
                        raise AgentToolError(
                            f"Unknown tool requested: {function_call.name}"
                        )

                    result = handler(**(function_call.args or {}))
                    function_responses.append(
                        types.Part.from_function_response(
                            name=function_call.name,
                            response={"result": result},
                        )
                    )

                response = self.chat.send_message(function_responses)
        except errors.ClientError as exc:
            raise AgentClientError from exc
        except errors.ServerError as exc:
            raise AgentServerError from exc
        except errors.APIError as exc:
            raise AgentGeneralError from exc

        return response.text or ""
