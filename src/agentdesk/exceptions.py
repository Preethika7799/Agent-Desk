class AgentDeskError(Exception):
    def __init__(self, message: str, *, code: str = "agentdesk_error") -> None:
        super().__init__(message)
        self.message = message
        self.code = code


class ConfigurationError(AgentDeskError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="configuration_error")


class ProviderError(AgentDeskError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="provider_error")


class WorkflowError(AgentDeskError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="workflow_error")


class ToolError(AgentDeskError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="tool_error")


class ApprovalError(AgentDeskError):
    def __init__(self, message: str) -> None:
        super().__init__(message, code="approval_error")
