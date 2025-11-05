// JSON Schema for workflow definition
export const workflowSchema = {
  $schema: "http://json-schema.org/draft-07/schema#",
  type: "object",
  properties: {
    id: { type: "string" },
    name: { type: "string" },
    nodes: {
      type: "array",
      items: {
        type: "object",
        properties: {
          id: { type: "string" },
          type: {
            type: "string",
            enum: ["input", "process", "condition", "output"]
          },
          position: {
            type: "object",
            properties: {
              x: { type: "number" },
              y: { type: "number" }
            },
            required: ["x", "y"]
          },
          data: {
            type: "object",
            properties: {
              label: { type: "string" },
              config: { type: "object" }
            },
            required: ["label"]
          }
        },
        required: ["id", "type", "position", "data"]
      }
    },
    edges: {
      type: "array",
      items: {
        type: "object",
        properties: {
          id: { type: "string" },
          source: { type: "string" },
          target: { type: "string" },
          sourceHandle: { type: "string" },
          targetHandle: { type: "string" }
        },
        required: ["id", "source", "target"]
      }
    }
  },
  required: ["id", "name", "nodes", "edges"]
};

// Node configuration schemas
export const nodeConfigSchemas = {
  input: {
    type: "object",
    properties: {
      inputType: {
        type: "string",
        enum: ["text", "number", "json", "file"]
      },
      defaultValue: {}
    },
    required: ["inputType"]
  },
  process: {
    type: "object",
    properties: {
      operation: {
        type: "string",
        enum: ["transform", "filter", "aggregate", "custom"]
      },
      script: { type: "string" },
      parameters: { type: "object" }
    },
    required: ["operation"]
  },
  condition: {
    type: "object",
    properties: {
      condition: { type: "string" },
      operator: {
        type: "string",
        enum: ["==", "!=", ">", "<", ">=", "<=", "contains"]
      },
      value: {}
    },
    required: ["condition", "operator"]
  },
  output: {
    type: "object",
    properties: {
      outputType: {
        type: "string",
        enum: ["console", "file", "api", "database"]
      },
      destination: { type: "string" }
    },
    required: ["outputType"]
  }
};
