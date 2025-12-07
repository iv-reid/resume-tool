"""
MCP (Model Context Protocol) Protocol Definitions
Defines the protocol structure for MCP communication.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Callable
from enum import Enum
import json


class MCPMessageType(Enum):
    """MCP message type enumeration."""
    REQUEST = "request"
    RESPONSE = "response"
    ERROR = "error"
    NOTIFICATION = "notification"


@dataclass
class MCPToolParameter:
    """
    MCP tool parameter definition.

    Attributes:
        name: Parameter name
        type: Parameter type (string, number, boolean, array, object)
        description: Parameter description
        required: Whether parameter is required
        enum: Optional list of allowed values
        default: Optional default value
    """
    name: str
    type: str
    description: str
    required: bool = True
    enum: Optional[List[Any]] = None
    default: Optional[Any] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format."""
        data = {
            'name': self.name,
            'type': self.type,
            'description': self.description,
            'required': self.required
        }
        if self.enum:
            data['enum'] = self.enum
        if self.default is not None:
            data['default'] = self.default
        return data


@dataclass
class MCPTool:
    """
    MCP tool definition.

    Attributes:
        name: Tool name
        description: Tool description
        parameters: List of tool parameters
        handler: Function to handle tool execution
    """
    name: str
    description: str
    parameters: List[MCPToolParameter] = field(default_factory=list)
    handler: Optional[Callable] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format for protocol."""
        return {
            'name': self.name,
            'description': self.description,
            'parameters': {
                param.name: {
                    'type': param.type,
                    'description': param.description,
                    'required': param.required,
                    **(
                        {'enum': param.enum} if param.enum else {}
                    ),
                    **(
                        {'default': param.default} if param.default is not None else {}
                    )
                }
                for param in self.parameters
            }
        }

    def execute(self, **kwargs) -> Any:
        """
        Execute the tool with provided parameters.

        Args:
            **kwargs: Tool parameters

        Returns:
            Tool execution result
        """
        if not self.handler:
            raise ValueError(f"No handler defined for tool {self.name}")

        # Validate required parameters
        for param in self.parameters:
            if param.required and param.name not in kwargs:
                raise ValueError(f"Missing required parameter: {param.name}")

        return self.handler(**kwargs)


@dataclass
class MCPMessage:
    """
    MCP message format.

    Attributes:
        type: Message type
        id: Message ID
        method: Method name (for requests)
        params: Method parameters (for requests)
        result: Result data (for responses)
        error: Error information (for errors)
        data: Additional data (for notifications)
    """
    type: MCPMessageType
    id: Optional[str] = None
    method: Optional[str] = None
    params: Optional[Dict[str, Any]] = None
    result: Optional[Any] = None
    error: Optional[Dict[str, Any]] = None
    data: Optional[Any] = None

    def to_json(self) -> str:
        """Convert message to JSON string."""
        data = {
            'type': self.type.value,
        }

        if self.id:
            data['id'] = self.id

        if self.method:
            data['method'] = self.method

        if self.params:
            data['params'] = self.params

        if self.result is not None:
            data['result'] = self.result

        if self.error:
            data['error'] = self.error

        if self.data is not None:
            data['data'] = self.data

        return json.dumps(data)

    @classmethod
    def from_json(cls, json_str: str) -> 'MCPMessage':
        """Create message from JSON string."""
        data = json.loads(json_str)
        return cls(
            type=MCPMessageType(data['type']),
            id=data.get('id'),
            method=data.get('method'),
            params=data.get('params'),
            result=data.get('result'),
            error=data.get('error'),
            data=data.get('data')
        )

    @staticmethod
    def create_request(message_id: str, method: str, params: Optional[Dict[str, Any]] = None) -> 'MCPMessage':
        """Create a request message."""
        return MCPMessage(
            type=MCPMessageType.REQUEST,
            id=message_id,
            method=method,
            params=params or {}
        )

    @staticmethod
    def create_response(message_id: str, result: Any) -> 'MCPMessage':
        """Create a response message."""
        return MCPMessage(
            type=MCPMessageType.RESPONSE,
            id=message_id,
            result=result
        )

    @staticmethod
    def create_error(message_id: str, error_code: int, error_message: str, error_data: Optional[Any] = None) -> 'MCPMessage':
        """Create an error message."""
        error = {
            'code': error_code,
            'message': error_message
        }
        if error_data:
            error['data'] = error_data

        return MCPMessage(
            type=MCPMessageType.ERROR,
            id=message_id,
            error=error
        )

    @staticmethod
    def create_notification(method: str, data: Any) -> 'MCPMessage':
        """Create a notification message."""
        return MCPMessage(
            type=MCPMessageType.NOTIFICATION,
            method=method,
            data=data
        )


class MCPErrorCode:
    """Standard MCP error codes."""
    PARSE_ERROR = -32700
    INVALID_REQUEST = -32600
    METHOD_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603
    SERVER_ERROR = -32000
    NOT_INITIALIZED = -32002
    UNKNOWN_ERROR_CODE = -32001
