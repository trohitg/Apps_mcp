from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Literal
from enum import Enum


class NodeType(str, Enum):
    INPUT = "input"
    PROCESS = "process"
    CONDITION = "condition"
    OUTPUT = "output"


class Position(BaseModel):
    x: float
    y: float


class NodeData(BaseModel):
    label: str
    config: Dict[str, Any] = Field(default_factory=dict)


class WorkflowNode(BaseModel):
    id: str
    type: NodeType
    position: Position
    data: NodeData


class WorkflowEdge(BaseModel):
    id: str
    source: str
    target: str
    sourceHandle: Optional[str] = None
    targetHandle: Optional[str] = None


class Workflow(BaseModel):
    id: str
    name: str
    nodes: List[WorkflowNode]
    edges: List[WorkflowEdge]


class ExecutionRequest(BaseModel):
    workflow: Workflow
    inputs: Dict[str, Any] = Field(default_factory=dict)


class ExecutionResult(BaseModel):
    success: bool
    outputs: Dict[str, Any] = Field(default_factory=dict)
    errors: List[str] = Field(default_factory=list)
    execution_log: List[str] = Field(default_factory=list)


# Node configuration schemas
class InputNodeConfig(BaseModel):
    inputType: Literal["text", "number", "json", "file"]
    defaultValue: Any = None


class ProcessNodeConfig(BaseModel):
    operation: Literal["transform", "filter", "aggregate", "custom"]
    script: Optional[str] = None
    parameters: Dict[str, Any] = Field(default_factory=dict)


class ConditionNodeConfig(BaseModel):
    condition: str
    operator: Literal["==", "!=", ">", "<", ">=", "<=", "contains"]
    value: Any


class OutputNodeConfig(BaseModel):
    outputType: Literal["console", "file", "api", "database"]
    destination: Optional[str] = None
