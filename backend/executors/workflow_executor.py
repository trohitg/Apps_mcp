import json
from typing import Any, Dict, List, Optional
from ..schemas.workflow_schema import (
    Workflow,
    WorkflowNode,
    NodeType,
    ExecutionResult
)


class WorkflowExecutor:
    """Executes workflows by processing nodes in dependency order."""

    def __init__(self, workflow: Workflow, initial_inputs: Dict[str, Any]):
        self.workflow = workflow
        self.initial_inputs = initial_inputs
        self.node_outputs: Dict[str, Any] = {}
        self.execution_log: List[str] = []
        self.errors: List[str] = []

    def execute(self) -> ExecutionResult:
        """Execute the workflow and return results."""
        try:
            # Build execution order based on edges
            execution_order = self._topological_sort()

            self.execution_log.append(f"Execution order: {execution_order}")

            # Execute nodes in order
            for node_id in execution_order:
                node = self._get_node_by_id(node_id)
                if node:
                    self._execute_node(node)

            return ExecutionResult(
                success=len(self.errors) == 0,
                outputs=self.node_outputs,
                errors=self.errors,
                execution_log=self.execution_log
            )
        except Exception as e:
            self.errors.append(f"Execution failed: {str(e)}")
            return ExecutionResult(
                success=False,
                outputs=self.node_outputs,
                errors=self.errors,
                execution_log=self.execution_log
            )

    def _topological_sort(self) -> List[str]:
        """Sort nodes in execution order using topological sort."""
        # Build adjacency list
        in_degree = {node.id: 0 for node in self.workflow.nodes}
        adj_list = {node.id: [] for node in self.workflow.nodes}

        for edge in self.workflow.edges:
            adj_list[edge.source].append(edge.target)
            in_degree[edge.target] += 1

        # Find nodes with no incoming edges
        queue = [node_id for node_id, degree in in_degree.items() if degree == 0]
        result = []

        while queue:
            node_id = queue.pop(0)
            result.append(node_id)

            for neighbor in adj_list[node_id]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        if len(result) != len(self.workflow.nodes):
            raise Exception("Workflow contains cycles")

        return result

    def _get_node_by_id(self, node_id: str) -> Optional[WorkflowNode]:
        """Get node by ID."""
        for node in self.workflow.nodes:
            if node.id == node_id:
                return node
        return None

    def _get_node_inputs(self, node: WorkflowNode) -> Dict[str, Any]:
        """Get inputs for a node from its parent nodes."""
        inputs = {}

        # Find edges that target this node
        for edge in self.workflow.edges:
            if edge.target == node.id:
                source_output = self.node_outputs.get(edge.source)
                if source_output is not None:
                    inputs[edge.source] = source_output

        # If no inputs from edges, use initial inputs for input nodes
        if not inputs and node.type == NodeType.INPUT:
            inputs = self.initial_inputs

        return inputs

    def _execute_node(self, node: WorkflowNode):
        """Execute a single node."""
        try:
            self.execution_log.append(f"Executing node {node.id} ({node.type})")

            inputs = self._get_node_inputs(node)
            config = node.data.config

            if node.type == NodeType.INPUT:
                output = self._execute_input_node(config, inputs)
            elif node.type == NodeType.PROCESS:
                output = self._execute_process_node(config, inputs)
            elif node.type == NodeType.CONDITION:
                output = self._execute_condition_node(config, inputs)
            elif node.type == NodeType.OUTPUT:
                output = self._execute_output_node(config, inputs)
            else:
                output = inputs

            self.node_outputs[node.id] = output
            self.execution_log.append(f"Node {node.id} output: {output}")

        except Exception as e:
            error_msg = f"Error executing node {node.id}: {str(e)}"
            self.errors.append(error_msg)
            self.execution_log.append(error_msg)
            self.node_outputs[node.id] = None

    def _execute_input_node(self, config: Dict[str, Any], inputs: Dict[str, Any]) -> Any:
        """Execute input node."""
        input_type = config.get('inputType', 'text')
        default_value = config.get('defaultValue')

        # Get value from inputs or use default
        value = inputs.get('value', default_value)

        # Type conversion
        if input_type == 'number' and value is not None:
            return float(value)
        elif input_type == 'json' and isinstance(value, str):
            return json.loads(value)

        return value

    def _execute_process_node(self, config: Dict[str, Any], inputs: Dict[str, Any]) -> Any:
        """Execute process node."""
        operation = config.get('operation', 'transform')
        script = config.get('script', '')
        parameters = config.get('parameters', {})

        # Get input data from first input
        input_data = list(inputs.values())[0] if inputs else None

        if operation == 'custom' and script:
            # Execute custom Python script
            local_vars = {
                'input_data': input_data,
                'params': parameters,
                'output': None
            }

            try:
                exec(script, {}, local_vars)
                return local_vars.get('output', input_data)
            except Exception as e:
                raise Exception(f"Script execution error: {str(e)}")

        elif operation == 'transform':
            # Simple transform - pass through or apply parameters
            if 'multiplier' in parameters and isinstance(input_data, (int, float)):
                return input_data * parameters['multiplier']
            return input_data

        elif operation == 'filter':
            # Filter operation
            if isinstance(input_data, list):
                filter_key = parameters.get('key')
                filter_value = parameters.get('value')
                if filter_key:
                    return [item for item in input_data if item.get(filter_key) == filter_value]
            return input_data

        elif operation == 'aggregate':
            # Aggregate operation
            if isinstance(input_data, list):
                agg_type = parameters.get('type', 'sum')
                if agg_type == 'sum':
                    return sum(input_data)
                elif agg_type == 'avg':
                    return sum(input_data) / len(input_data) if input_data else 0
                elif agg_type == 'count':
                    return len(input_data)
            return input_data

        return input_data

    def _execute_condition_node(self, config: Dict[str, Any], inputs: Dict[str, Any]) -> bool:
        """Execute condition node."""
        condition_field = config.get('condition', '')
        operator = config.get('operator', '==')
        compare_value = config.get('value')

        # Get input data from first input
        input_data = list(inputs.values())[0] if inputs else None

        # Extract field value if specified
        if condition_field and isinstance(input_data, dict):
            field_value = input_data.get(condition_field)
        else:
            field_value = input_data

        # Perform comparison
        try:
            if operator == '==':
                return field_value == compare_value
            elif operator == '!=':
                return field_value != compare_value
            elif operator == '>':
                return float(field_value) > float(compare_value)
            elif operator == '<':
                return float(field_value) < float(compare_value)
            elif operator == '>=':
                return float(field_value) >= float(compare_value)
            elif operator == '<=':
                return float(field_value) <= float(compare_value)
            elif operator == 'contains':
                return compare_value in str(field_value)
        except Exception as e:
            raise Exception(f"Condition evaluation error: {str(e)}")

        return False

    def _execute_output_node(self, config: Dict[str, Any], inputs: Dict[str, Any]) -> Any:
        """Execute output node."""
        output_type = config.get('outputType', 'console')
        destination = config.get('destination', '')

        # Get input data from all inputs
        output_data = inputs

        if output_type == 'console':
            self.execution_log.append(f"Console output: {json.dumps(output_data, indent=2)}")
        elif output_type == 'file':
            self.execution_log.append(f"Would write to file: {destination}")
        elif output_type == 'api':
            self.execution_log.append(f"Would send to API: {destination}")
        elif output_type == 'database':
            self.execution_log.append(f"Would save to database: {destination}")

        return output_data
