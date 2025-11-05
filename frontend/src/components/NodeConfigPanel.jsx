import { useState, useEffect } from 'react';

const NodeConfigPanel = ({ node, onUpdateConfig }) => {
  const [config, setConfig] = useState(node.data.config || {});

  useEffect(() => {
    setConfig(node.data.config || {});
  }, [node]);

  const handleConfigChange = (key, value) => {
    const newConfig = { ...config, [key]: value };
    setConfig(newConfig);
    onUpdateConfig(node.id, newConfig);
  };

  const renderInputConfig = () => (
    <div>
      <label style={labelStyle}>Input Type:</label>
      <select
        value={config.inputType || 'text'}
        onChange={(e) => handleConfigChange('inputType', e.target.value)}
        style={inputStyle}
      >
        <option value="text">Text</option>
        <option value="number">Number</option>
        <option value="json">JSON</option>
        <option value="file">File</option>
      </select>

      <label style={labelStyle}>Default Value:</label>
      <input
        type="text"
        value={config.defaultValue || ''}
        onChange={(e) => handleConfigChange('defaultValue', e.target.value)}
        style={inputStyle}
        placeholder="Enter default value"
      />
    </div>
  );

  const renderProcessConfig = () => (
    <div>
      <label style={labelStyle}>Operation:</label>
      <select
        value={config.operation || 'transform'}
        onChange={(e) => handleConfigChange('operation', e.target.value)}
        style={inputStyle}
      >
        <option value="transform">Transform</option>
        <option value="filter">Filter</option>
        <option value="aggregate">Aggregate</option>
        <option value="custom">Custom</option>
      </select>

      <label style={labelStyle}>Python Script:</label>
      <textarea
        value={config.script || ''}
        onChange={(e) => handleConfigChange('script', e.target.value)}
        style={{ ...inputStyle, minHeight: '100px', fontFamily: 'monospace' }}
        placeholder="# Python code here&#10;# Input available as 'input_data'&#10;# Return result as 'output'"
      />

      <label style={labelStyle}>Parameters (JSON):</label>
      <textarea
        value={config.parameters ? JSON.stringify(config.parameters, null, 2) : '{}'}
        onChange={(e) => {
          try {
            const params = JSON.parse(e.target.value);
            handleConfigChange('parameters', params);
          } catch (err) {
            // Invalid JSON, ignore
          }
        }}
        style={{ ...inputStyle, minHeight: '60px', fontFamily: 'monospace' }}
        placeholder="{}"
      />
    </div>
  );

  const renderConditionConfig = () => (
    <div>
      <label style={labelStyle}>Condition Field:</label>
      <input
        type="text"
        value={config.condition || ''}
        onChange={(e) => handleConfigChange('condition', e.target.value)}
        style={inputStyle}
        placeholder="e.g., value, result.status"
      />

      <label style={labelStyle}>Operator:</label>
      <select
        value={config.operator || '=='}
        onChange={(e) => handleConfigChange('operator', e.target.value)}
        style={inputStyle}
      >
        <option value="==">Equal (==)</option>
        <option value="!=">Not Equal (!=)</option>
        <option value=">">Greater Than (&gt;)</option>
        <option value="<">Less Than (&lt;)</option>
        <option value=">=">Greater or Equal (&gt;=)</option>
        <option value="<=">Less or Equal (&lt;=)</option>
        <option value="contains">Contains</option>
      </select>

      <label style={labelStyle}>Value:</label>
      <input
        type="text"
        value={config.value || ''}
        onChange={(e) => handleConfigChange('value', e.target.value)}
        style={inputStyle}
        placeholder="Comparison value"
      />
    </div>
  );

  const renderOutputConfig = () => (
    <div>
      <label style={labelStyle}>Output Type:</label>
      <select
        value={config.outputType || 'console'}
        onChange={(e) => handleConfigChange('outputType', e.target.value)}
        style={inputStyle}
      >
        <option value="console">Console</option>
        <option value="file">File</option>
        <option value="api">API</option>
        <option value="database">Database</option>
      </select>

      <label style={labelStyle}>Destination:</label>
      <input
        type="text"
        value={config.destination || ''}
        onChange={(e) => handleConfigChange('destination', e.target.value)}
        style={inputStyle}
        placeholder="Output destination"
      />
    </div>
  );

  const labelStyle = {
    display: 'block',
    marginTop: '15px',
    marginBottom: '5px',
    fontWeight: 'bold',
    color: '#334155',
  };

  const inputStyle = {
    width: '100%',
    padding: '8px',
    borderRadius: '4px',
    border: '1px solid #cbd5e1',
    fontSize: '14px',
  };

  return (
    <div>
      <h3 style={{ marginTop: 0, color: '#1e293b' }}>Configure Node</h3>
      <div style={{
        padding: '10px',
        background: 'white',
        borderRadius: '8px',
        marginBottom: '10px'
      }}>
        <strong>ID:</strong> {node.id}<br />
        <strong>Type:</strong> {node.type}<br />
        <strong>Label:</strong> {node.data.label}
      </div>

      <div style={{
        padding: '15px',
        background: 'white',
        borderRadius: '8px',
      }}>
        {node.type === 'input' && renderInputConfig()}
        {node.type === 'process' && renderProcessConfig()}
        {node.type === 'condition' && renderConditionConfig()}
        {node.type === 'output' && renderOutputConfig()}
      </div>
    </div>
  );
};

export default NodeConfigPanel;
