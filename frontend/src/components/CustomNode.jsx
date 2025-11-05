import { memo } from 'react';
import { Handle, Position } from 'reactflow';

const CustomNode = ({ data, type }) => {
  const getNodeColor = () => {
    switch (type) {
      case 'input': return '#4ade80';
      case 'process': return '#60a5fa';
      case 'condition': return '#fbbf24';
      case 'output': return '#f87171';
      default: return '#94a3b8';
    }
  };

  const nodeStyle = {
    padding: '10px 20px',
    borderRadius: '8px',
    background: getNodeColor(),
    color: 'white',
    border: '2px solid #1e293b',
    minWidth: '150px',
    textAlign: 'center',
    fontWeight: 'bold',
  };

  return (
    <div style={nodeStyle}>
      {type !== 'input' && (
        <Handle
          type="target"
          position={Position.Top}
          style={{ background: '#1e293b' }}
        />
      )}
      <div>{data.label}</div>
      {data.config && Object.keys(data.config).length > 0 && (
        <div style={{ fontSize: '10px', marginTop: '5px', opacity: 0.8 }}>
          {JSON.stringify(data.config, null, 2).substring(0, 50)}...
        </div>
      )}
      {type !== 'output' && (
        <Handle
          type="source"
          position={Position.Bottom}
          style={{ background: '#1e293b' }}
        />
      )}
    </div>
  );
};

export default memo(CustomNode);
