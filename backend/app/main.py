from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from schemas.workflow_schema import ExecutionRequest, ExecutionResult, Workflow
from executors.workflow_executor import WorkflowExecutor

app = FastAPI(
    title="Workflow Execution API",
    description="Python backend for executing JSON schema-based workflows",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "message": "Workflow Execution API is running",
        "version": "1.0.0"
    }


@app.post("/api/execute", response_model=ExecutionResult)
async def execute_workflow(request: ExecutionRequest):
    """
    Execute a workflow with the provided inputs.

    Args:
        request: ExecutionRequest containing workflow definition and inputs

    Returns:
        ExecutionResult with outputs, errors, and execution log
    """
    try:
        # Validate workflow
        if not request.workflow.nodes:
            raise HTTPException(
                status_code=400,
                detail="Workflow must contain at least one node"
            )

        # Create executor and run workflow
        executor = WorkflowExecutor(request.workflow, request.inputs)
        result = executor.execute()

        return result

    except Exception as e:
        return ExecutionResult(
            success=False,
            outputs={},
            errors=[f"Execution error: {str(e)}"],
            execution_log=[]
        )


@app.post("/api/validate", response_model=dict)
async def validate_workflow(workflow: Workflow):
    """
    Validate a workflow structure without executing it.

    Args:
        workflow: Workflow definition to validate

    Returns:
        Validation result with any errors or warnings
    """
    errors = []
    warnings = []

    # Check for nodes
    if not workflow.nodes:
        errors.append("Workflow must contain at least one node")

    # Check for disconnected nodes
    node_ids = {node.id for node in workflow.nodes}
    connected_nodes = set()

    for edge in workflow.edges:
        if edge.source not in node_ids:
            errors.append(f"Edge references non-existent source node: {edge.source}")
        if edge.target not in node_ids:
            errors.append(f"Edge references non-existent target node: {edge.target}")

        connected_nodes.add(edge.source)
        connected_nodes.add(edge.target)

    # Find input and output nodes
    input_nodes = [n for n in workflow.nodes if n.type == "input"]
    output_nodes = [n for n in workflow.nodes if n.type == "output"]

    if not input_nodes:
        warnings.append("Workflow has no input nodes")

    if not output_nodes:
        warnings.append("Workflow has no output nodes")

    # Check for disconnected nodes (except single-node workflows)
    if len(workflow.nodes) > 1:
        disconnected = node_ids - connected_nodes
        if disconnected:
            warnings.append(f"Disconnected nodes found: {list(disconnected)}")

    # Try to detect cycles
    try:
        executor = WorkflowExecutor(workflow, {})
        executor._topological_sort()
    except Exception as e:
        errors.append(f"Workflow validation error: {str(e)}")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings
    }


@app.get("/api/node-types")
async def get_node_types():
    """Get available node types and their configurations."""
    return {
        "node_types": [
            {
                "type": "input",
                "label": "Input Node",
                "description": "Receives input data for the workflow",
                "config_schema": {
                    "inputType": ["text", "number", "json", "file"],
                    "defaultValue": "any"
                }
            },
            {
                "type": "process",
                "label": "Process Node",
                "description": "Processes data using operations or custom Python scripts",
                "config_schema": {
                    "operation": ["transform", "filter", "aggregate", "custom"],
                    "script": "string (Python code)",
                    "parameters": "object"
                }
            },
            {
                "type": "condition",
                "label": "Condition Node",
                "description": "Evaluates conditions and returns boolean results",
                "config_schema": {
                    "condition": "string (field name)",
                    "operator": ["==", "!=", ">", "<", ">=", "<=", "contains"],
                    "value": "any"
                }
            },
            {
                "type": "output",
                "label": "Output Node",
                "description": "Outputs workflow results to various destinations",
                "config_schema": {
                    "outputType": ["console", "file", "api", "database"],
                    "destination": "string"
                }
            }
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
