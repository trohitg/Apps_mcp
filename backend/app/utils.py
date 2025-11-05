import json
from typing import Dict, Any
from pathlib import Path


def save_workflow_to_file(workflow: Dict[str, Any], filepath: str) -> None:
    """
    Save a workflow to a JSON file.

    Args:
        workflow: Workflow dictionary
        filepath: Path to save the workflow
    """
    with open(filepath, 'w') as f:
        json.dump(workflow, f, indent=2)


def load_workflow_from_file(filepath: str) -> Dict[str, Any]:
    """
    Load a workflow from a JSON file.

    Args:
        filepath: Path to the workflow file

    Returns:
        Workflow dictionary
    """
    with open(filepath, 'r') as f:
        return json.load(f)


def validate_workflow_structure(workflow: Dict[str, Any]) -> tuple[bool, list[str]]:
    """
    Validate the structure of a workflow.

    Args:
        workflow: Workflow dictionary

    Returns:
        Tuple of (is_valid, error_messages)
    """
    errors = []

    # Check required fields
    if 'id' not in workflow:
        errors.append("Workflow must have an 'id' field")
    if 'name' not in workflow:
        errors.append("Workflow must have a 'name' field")
    if 'nodes' not in workflow:
        errors.append("Workflow must have a 'nodes' field")
    if 'edges' not in workflow:
        errors.append("Workflow must have an 'edges' field")

    if errors:
        return False, errors

    # Validate nodes
    if not isinstance(workflow['nodes'], list):
        errors.append("'nodes' must be a list")
    else:
        node_ids = set()
        for idx, node in enumerate(workflow['nodes']):
            if 'id' not in node:
                errors.append(f"Node at index {idx} missing 'id'")
            else:
                node_ids.add(node['id'])
            if 'type' not in node:
                errors.append(f"Node {node.get('id', idx)} missing 'type'")

    # Validate edges
    if not isinstance(workflow['edges'], list):
        errors.append("'edges' must be a list")
    else:
        for idx, edge in enumerate(workflow['edges']):
            if 'source' not in edge:
                errors.append(f"Edge at index {idx} missing 'source'")
            if 'target' not in edge:
                errors.append(f"Edge at index {idx} missing 'target'")

    return len(errors) == 0, errors


def create_example_workflow() -> Dict[str, Any]:
    """
    Create an example workflow for testing.

    Returns:
        Example workflow dictionary
    """
    return {
        "id": "example_1",
        "name": "Example Workflow",
        "nodes": [
            {
                "id": "input_1",
                "type": "input",
                "position": {"x": 100, "y": 100},
                "data": {
                    "label": "Number Input",
                    "config": {
                        "inputType": "number",
                        "defaultValue": 10
                    }
                }
            },
            {
                "id": "process_1",
                "type": "process",
                "position": {"x": 100, "y": 200},
                "data": {
                    "label": "Multiply by 2",
                    "config": {
                        "operation": "custom",
                        "script": "output = input_data * 2"
                    }
                }
            },
            {
                "id": "output_1",
                "type": "output",
                "position": {"x": 100, "y": 300},
                "data": {
                    "label": "Console Output",
                    "config": {
                        "outputType": "console"
                    }
                }
            }
        ],
        "edges": [
            {
                "id": "e1",
                "source": "input_1",
                "target": "process_1"
            },
            {
                "id": "e2",
                "source": "process_1",
                "target": "output_1"
            }
        ]
    }
