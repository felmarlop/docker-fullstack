from rest_framework.exceptions import APIException


class AgentGeneralError(APIException):
    status_code = 502
    default_detail = "An error occurred while communicating with the AI agent."
    default_code = "agent_general_error"


class AgentClientError(APIException):
    status_code = 502
    default_detail = "The AI agent rejected the request."
    default_code = "agent_client_error"


class AgentToolError(APIException):
    status_code = 502
    default_detail = "The AI agent requested an unknown tool or wrong arguments."
    default_code = "agent_tool_error"


class AgentServerError(APIException):
    status_code = 503
    default_detail = "The AI agent is temporarily unavailable."
    default_code = "agent_server_error"


class AgentTimeoutError(APIException):
    status_code = 504
    default_detail = "The AI agent request timed out. Please try again."
    default_code = "agent_timeout"
