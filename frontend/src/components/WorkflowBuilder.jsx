import { useState, useCallback, useRef } from 'react';
import ReactFlow, {
  addEdge,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  ReactFlowProvider,
} from 'reactflow';
import 'reactflow/dist/style.css';
import CustomNode from './CustomNode';
import NodeConfigPanel from './NodeConfigPanel';
import axios from 'axios';

const nodeTypes = {
  input: CustomNode,
  process: CustomNode,
  condition: CustomNode,
  output: CustomNode,
};

const initialNodes = [
  {
    id: '1',
    type: 'input',
    position: { x: 250, y: 50 },
    data: { label: 'Input Node', config: { inputType: 'text' } },
  },
];

const WorkflowBuilder = () => {
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [selectedNode, setSelectedNode] = useState(null);
  const [executionResult, setExecutionResult] = useState(null);
  const [isExecuting, setIsExecuting] = useState(false);
  const reactFlowWrapper = useRef(null);
  const [workflowName, setWorkflowName] = useState('My Workflow');

  const onConnect = useCallback(
    (params) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  );

  const onNodeClick = useCallback((event, node) => {
    setSelectedNode(node);
  }, []);

  const addNode = (type) => {
    const newNode = {
      id: `${Date.now()}`,
      type,
      position: { x: Math.random() * 400, y: Math.random() * 400 },
      data: {
        label: `${type.charAt(0).toUpperCase() + type.slice(1)} Node`,
        config: {}
      },
    };
    setNodes((nds) => nds.concat(newNode));
  };

  const updateNodeConfig = (nodeId, config) => {
    setNodes((nds) =>
      nds.map((node) => {
        if (node.id === nodeId) {
          return {
            ...node,
            data: {
              ...node.data,
              config,
            },
          };
        }
        return node;
      })
    );
  };

  const exportWorkflow = () => {
    const workflow = {
      id: Date.now().toString(),
      name: workflowName,
      nodes,
      edges,
    };
    const dataStr = JSON.stringify(workflow, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${workflowName.replace(/\s/g, '_')}.json`;
    link.click();
  };

  const importWorkflow = (event) => {
    const file = event.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (e) => {
        try {
          const workflow = JSON.parse(e.target.result);
          setWorkflowName(workflow.name || 'Imported Workflow');
          setNodes(workflow.nodes || []);
          setEdges(workflow.edges || []);
        } catch (error) {
          alert('Error importing workflow: ' + error.message);
        }
      };
      reader.readAsText(file);
    }
  };

  const executeWorkflow = async () => {
    setIsExecuting(true);
    setExecutionResult(null);

    const workflow = {
      id: Date.now().toString(),
      name: workflowName,
      nodes,
      edges,
    };

    try {
      const response = await axios.post('/api/execute', {
        workflow,
        inputs: {},
      });
      setExecutionResult(response.data);
    } catch (error) {
      setExecutionResult({
        success: false,
        outputs: {},
        errors: [error.response?.data?.detail || error.message],
        execution_log: [],
      });
    } finally {
      setIsExecuting(false);
    }
  };

  const buttonStyle = {
    margin: '0 5px',
    padding: '8px 16px',
    borderRadius: '4px',
    border: 'none',
    cursor: 'pointer',
    fontWeight: 'bold',
    transition: 'background 0.2s',
  };

  return (
    <div style={{ width: '100vw', height: '100vh', display: 'flex', flexDirection: 'column' }}>
      <div style={{
        padding: '10px',
        background: '#1e293b',
        color: 'white',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center'
      }}>
        <div>
          <input
            type="text"
            value={workflowName}
            onChange={(e) => setWorkflowName(e.target.value)}
            style={{
              padding: '8px',
              fontSize: '16px',
              borderRadius: '4px',
              border: 'none',
              marginRight: '10px',
            }}
          />
        </div>
        <div>
          <button onClick={() => addNode('input')} style={{ ...buttonStyle, background: '#4ade80' }}>
            + Input
          </button>
          <button onClick={() => addNode('process')} style={{ ...buttonStyle, background: '#60a5fa' }}>
            + Process
          </button>
          <button onClick={() => addNode('condition')} style={{ ...buttonStyle, background: '#fbbf24' }}>
            + Condition
          </button>
          <button onClick={() => addNode('output')} style={{ ...buttonStyle, background: '#f87171' }}>
            + Output
          </button>
          <button onClick={exportWorkflow} style={{ ...buttonStyle, background: '#8b5cf6' }}>
            Export
          </button>
          <label style={{ ...buttonStyle, background: '#06b6d4', display: 'inline-block' }}>
            Import
            <input
              type="file"
              accept=".json"
              onChange={importWorkflow}
              style={{ display: 'none' }}
            />
          </label>
          <button
            onClick={executeWorkflow}
            disabled={isExecuting}
            style={{
              ...buttonStyle,
              background: isExecuting ? '#64748b' : '#10b981',
              cursor: isExecuting ? 'not-allowed' : 'pointer'
            }}
          >
            {isExecuting ? 'Executing...' : 'Execute'}
          </button>
        </div>
      </div>

      <div style={{ display: 'flex', flex: 1 }}>
        <div ref={reactFlowWrapper} style={{ flex: 1 }}>
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            onNodeClick={onNodeClick}
            nodeTypes={nodeTypes}
            fitView
          >
            <Background />
            <Controls />
            <MiniMap />
          </ReactFlow>
        </div>

        <div style={{
          width: '350px',
          background: '#f1f5f9',
          padding: '20px',
          overflowY: 'auto',
          borderLeft: '2px solid #cbd5e1'
        }}>
          {selectedNode ? (
            <NodeConfigPanel
              node={selectedNode}
              onUpdateConfig={updateNodeConfig}
            />
          ) : (
            <div style={{ color: '#64748b', textAlign: 'center', marginTop: '20px' }}>
              Select a node to configure
            </div>
          )}

          {executionResult && (
            <div style={{
              marginTop: '20px',
              padding: '15px',
              background: executionResult.success ? '#d1fae5' : '#fee2e2',
              borderRadius: '8px',
              border: `2px solid ${executionResult.success ? '#10b981' : '#ef4444'}`
            }}>
              <h3 style={{ margin: '0 0 10px 0' }}>
                {executionResult.success ? 'Execution Success' : 'Execution Failed'}
              </h3>
              {executionResult.errors.length > 0 && (
                <div>
                  <strong>Errors:</strong>
                  <ul>
                    {executionResult.errors.map((error, idx) => (
                      <li key={idx}>{error}</li>
                    ))}
                  </ul>
                </div>
              )}
              {executionResult.execution_log.length > 0 && (
                <div>
                  <strong>Execution Log:</strong>
                  <pre style={{ fontSize: '12px', background: 'white', padding: '10px', borderRadius: '4px' }}>
                    {executionResult.execution_log.join('\n')}
                  </pre>
                </div>
              )}
              {Object.keys(executionResult.outputs).length > 0 && (
                <div>
                  <strong>Outputs:</strong>
                  <pre style={{ fontSize: '12px', background: 'white', padding: '10px', borderRadius: '4px' }}>
                    {JSON.stringify(executionResult.outputs, null, 2)}
                  </pre>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

const WorkflowBuilderWrapper = () => (
  <ReactFlowProvider>
    <WorkflowBuilder />
  </ReactFlowProvider>
);

export default WorkflowBuilderWrapper;
