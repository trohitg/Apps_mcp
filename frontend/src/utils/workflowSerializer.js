import { workflowSchema } from '../schemas/workflowSchema';

/**
 * Serializes a workflow to JSON
 */
export const serializeWorkflow = (workflow) => {
  try {
    return JSON.stringify(workflow, null, 2);
  } catch (error) {
    throw new Error(`Serialization failed: ${error.message}`);
  }
};

/**
 * Deserializes a workflow from JSON
 */
export const deserializeWorkflow = (jsonString) => {
  try {
    const workflow = JSON.parse(jsonString);
    validateWorkflow(workflow);
    return workflow;
  } catch (error) {
    throw new Error(`Deserialization failed: ${error.message}`);
  }
};

/**
 * Validates a workflow against the JSON schema
 */
export const validateWorkflow = (workflow) => {
  // Basic validation
  if (!workflow.id) {
    throw new Error('Workflow must have an id');
  }
  if (!workflow.name) {
    throw new Error('Workflow must have a name');
  }
  if (!Array.isArray(workflow.nodes)) {
    throw new Error('Workflow must have a nodes array');
  }
  if (!Array.isArray(workflow.edges)) {
    throw new Error('Workflow must have an edges array');
  }

  // Validate nodes
  workflow.nodes.forEach((node, index) => {
    if (!node.id) {
      throw new Error(`Node at index ${index} must have an id`);
    }
    if (!node.type) {
      throw new Error(`Node ${node.id} must have a type`);
    }
    if (!['input', 'process', 'condition', 'output'].includes(node.type)) {
      throw new Error(`Node ${node.id} has invalid type: ${node.type}`);
    }
    if (!node.position || typeof node.position.x !== 'number' || typeof node.position.y !== 'number') {
      throw new Error(`Node ${node.id} must have valid position with x and y coordinates`);
    }
    if (!node.data || !node.data.label) {
      throw new Error(`Node ${node.id} must have data with a label`);
    }
  });

  // Validate edges
  const nodeIds = new Set(workflow.nodes.map(n => n.id));
  workflow.edges.forEach((edge, index) => {
    if (!edge.id) {
      throw new Error(`Edge at index ${index} must have an id`);
    }
    if (!edge.source) {
      throw new Error(`Edge ${edge.id} must have a source`);
    }
    if (!edge.target) {
      throw new Error(`Edge ${edge.id} must have a target`);
    }
    if (!nodeIds.has(edge.source)) {
      throw new Error(`Edge ${edge.id} references non-existent source node: ${edge.source}`);
    }
    if (!nodeIds.has(edge.target)) {
      throw new Error(`Edge ${edge.id} references non-existent target node: ${edge.target}`);
    }
  });

  return true;
};

/**
 * Exports workflow to a downloadable file
 */
export const exportWorkflowToFile = (workflow, filename) => {
  const json = serializeWorkflow(workflow);
  const blob = new Blob([json], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename || `workflow_${workflow.id}.json`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
};

/**
 * Imports workflow from a file
 */
export const importWorkflowFromFile = (file) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();

    reader.onload = (event) => {
      try {
        const workflow = deserializeWorkflow(event.target.result);
        resolve(workflow);
      } catch (error) {
        reject(error);
      }
    };

    reader.onerror = () => {
      reject(new Error('Failed to read file'));
    };

    reader.readAsText(file);
  });
};
