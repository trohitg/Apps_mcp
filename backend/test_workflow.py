#!/usr/bin/env python3
"""
Test script to execute workflows directly without the API.
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from schemas.workflow_schema import Workflow, ExecutionRequest
from executors.workflow_executor import WorkflowExecutor
from app.utils import create_example_workflow, load_workflow_from_file
import json


def test_example_workflow():
    """Test the built-in example workflow."""
    print("=" * 60)
    print("Testing Example Workflow")
    print("=" * 60)

    # Create example workflow
    workflow_dict = create_example_workflow()
    print(f"\nWorkflow: {workflow_dict['name']}")
    print(f"Nodes: {len(workflow_dict['nodes'])}")
    print(f"Edges: {len(workflow_dict['edges'])}")

    # Convert to Pydantic model
    workflow = Workflow(**workflow_dict)

    # Execute
    executor = WorkflowExecutor(workflow, {})
    result = executor.execute()

    # Print results
    print(f"\nExecution Success: {result.success}")
    print(f"\nExecution Log:")
    for log in result.execution_log:
        print(f"  {log}")

    if result.errors:
        print(f"\nErrors:")
        for error in result.errors:
            print(f"  {error}")

    print(f"\nOutputs:")
    print(json.dumps(result.outputs, indent=2))


def test_custom_workflow():
    """Test a custom workflow with Python script."""
    print("\n" + "=" * 60)
    print("Testing Custom Script Workflow")
    print("=" * 60)

    workflow_dict = {
        "id": "custom_test",
        "name": "Custom Script Test",
        "nodes": [
            {
                "id": "input_1",
                "type": "input",
                "position": {"x": 0, "y": 0},
                "data": {
                    "label": "Input",
                    "config": {
                        "inputType": "number",
                        "defaultValue": 5
                    }
                }
            },
            {
                "id": "process_1",
                "type": "process",
                "position": {"x": 0, "y": 100},
                "data": {
                    "label": "Custom Calculation",
                    "config": {
                        "operation": "custom",
                        "script": """
# Calculate factorial
def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n - 1)

output = {
    'input': input_data,
    'factorial': factorial(int(input_data)),
    'squared': input_data ** 2
}
"""
                    }
                }
            },
            {
                "id": "output_1",
                "type": "output",
                "position": {"x": 0, "y": 200},
                "data": {
                    "label": "Results",
                    "config": {
                        "outputType": "console"
                    }
                }
            }
        ],
        "edges": [
            {"id": "e1", "source": "input_1", "target": "process_1"},
            {"id": "e2", "source": "process_1", "target": "output_1"}
        ]
    }

    workflow = Workflow(**workflow_dict)
    executor = WorkflowExecutor(workflow, {})
    result = executor.execute()

    print(f"\nExecution Success: {result.success}")
    print(f"\nOutputs:")
    print(json.dumps(result.outputs, indent=2))


def test_condition_workflow():
    """Test a workflow with conditions."""
    print("\n" + "=" * 60)
    print("Testing Condition Workflow")
    print("=" * 60)

    workflow_dict = {
        "id": "condition_test",
        "name": "Condition Test",
        "nodes": [
            {
                "id": "input_1",
                "type": "input",
                "position": {"x": 0, "y": 0},
                "data": {
                    "label": "Number Input",
                    "config": {
                        "inputType": "number",
                        "defaultValue": 42
                    }
                }
            },
            {
                "id": "condition_1",
                "type": "condition",
                "position": {"x": 0, "y": 100},
                "data": {
                    "label": "Check > 20",
                    "config": {
                        "condition": "",
                        "operator": ">",
                        "value": "20"
                    }
                }
            },
            {
                "id": "output_1",
                "type": "output",
                "position": {"x": 0, "y": 200},
                "data": {
                    "label": "Result",
                    "config": {
                        "outputType": "console"
                    }
                }
            }
        ],
        "edges": [
            {"id": "e1", "source": "input_1", "target": "condition_1"},
            {"id": "e2", "source": "condition_1", "target": "output_1"}
        ]
    }

    workflow = Workflow(**workflow_dict)
    executor = WorkflowExecutor(workflow, {})
    result = executor.execute()

    print(f"\nExecution Success: {result.success}")
    print(f"\nCondition Result: {result.outputs.get('condition_1')}")


if __name__ == "__main__":
    test_example_workflow()
    test_custom_workflow()
    test_condition_workflow()

    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)
