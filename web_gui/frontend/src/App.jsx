import React, { useState, useEffect, useRef, useMemo } from 'react';
import ReactFlow, { Background, Controls, Handle, Position } from 'reactflow';
import 'reactflow/dist/style.css';
import { Activity, Power, Users, Trash2, UserPlus, Monitor, Server } from 'lucide-react';

const nodeDescriptions = {
  'UE': 'User Equipment (Simulated or Real phone). Shows connected subscriber data.',
  'gNB': 'Next Generation NodeB (Base Station). Connects UE to the 5G Core.',
  'UPF': 'User Plane Function. Handles data routing and packet inspection.',
  'AMF': 'Access and Mobility Management Function. Handles registration and mobility.',
  'SMF': 'Session Management Function. Manages PDU sessions and allocates IP addresses.',
  'AUSF': 'Authentication Server Function. Performs authentication with UDM.',
  'UDM': 'Unified Data Management. Manages subscriber data profiles.',
  'NSSF': 'Network Slice Selection Function. Selects the network slice instances.',
  'PCF': 'Policy Control Function. Applies policy rules to data flows.',
  'NRF': 'Network Repository Function. Service discovery for core network functions.',
  'UDR': 'Unified Data Repository. Stores subscriber and policy data.',
  'Internet': 'External Data Network (DN).',
  'mongo': 'MongoDB Database (Stores Open5GS state).',
  'webui': 'Open5GS WebUI Interface.',
  'grafana': 'Grafana Dashboards (Monitoring & Analytics).',
  'metrics': 'Prometheus Metrics Collector.',
  'portainer': 'Portainer Docker Container Management UI.'
};

// Custom Node component to handle tooltips
const TooltipNode = ({ data }) => {
  return (
    <>
      <Handle type="target" position={Position.Top} style={{ background: '#555' }} />
      <Handle type="source" position={Position.Bottom} style={{ background: '#555' }} />
      <div>{data.label}</div>
      <div className="custom-tooltip">
        <div className="tooltip-title">{data.label} Info</div>
        <div style={{ marginBottom: '8px', fontStyle: 'italic', fontSize: '10px' }}>{data.description}</div>
        
        {data.config && Object.entries(data.config).map(([key, val]) => (
           <div key={key} style={{ marginTop: '2px' }}><strong>{key}:</strong> {val}</div>
        ))}

        {data.subInfo && (
          <div style={{ marginTop: '8px', color: '#60a5fa', borderTop: '1px dashed #4ade80', paddingTop: '5px' }}>
            <strong>[LIVE] Active Sub:</strong><br/>
            {data.subInfo}
          </div>
        )}
      </div>
    </>
  );
};

const baseInitialNodes = [
  { id: 'gNB', type: 'tooltipNode', data: { label: 'gNB', description: nodeDescriptions['gNB'] }, position: { x: 200, y: 250 } },
  { id: 'UPF', type: 'tooltipNode', data: { label: 'UPF', description: nodeDescriptions['UPF'] }, position: { x: 400, y: 400 } },
  { id: 'AMF', type: 'tooltipNode', data: { label: 'AMF', description: nodeDescriptions['AMF'] }, position: { x: 400, y: 150 } },
  { id: 'SMF', type: 'tooltipNode', data: { label: 'SMF', description: nodeDescriptions['SMF'] }, position: { x: 600, y: 300 } },
  { id: 'AUSF', type: 'tooltipNode', data: { label: 'AUSF', description: nodeDescriptions['AUSF'] }, position: { x: 600, y: 100 } },
  { id: 'UDM', type: 'tooltipNode', data: { label: 'UDM', description: nodeDescriptions['UDM'] }, position: { x: 600, y: 200 } },
  { id: 'NSSF', type: 'tooltipNode', data: { label: 'NSSF', description: nodeDescriptions['NSSF'] }, position: { x: 400, y: 50 } },
  { id: 'PCF', type: 'tooltipNode', data: { label: 'PCF', description: nodeDescriptions['PCF'] }, position: { x: 800, y: 300 } },
  { id: 'NRF', type: 'tooltipNode', data: { label: 'NRF', description: nodeDescriptions['NRF'] }, position: { x: 500, y: 50 } },
  { id: 'UDR', type: 'tooltipNode', data: { label: 'UDR', description: nodeDescriptions['UDR'] }, position: { x: 800, y: 200 } },
  { id: 'Internet', type: 'tooltipNode', data: { label: 'Internet', description: nodeDescriptions['Internet'] }, position: { x: 800, y: 400 } },
  { id: 'mongo', type: 'tooltipNode', data: { label: 'mongo', description: nodeDescriptions['mongo'] }, position: { x: 1000, y: 100 } },
  { id: 'webui', type: 'tooltipNode', data: { label: 'webui', description: nodeDescriptions['webui'] }, position: { x: 1000, y: 200 } },
  { id: 'metrics', type: 'tooltipNode', data: { label: 'metrics', description: nodeDescriptions['metrics'] }, position: { x: 1000, y: 300 } },
  { id: 'grafana', type: 'tooltipNode', data: { label: 'grafana', description: nodeDescriptions['grafana'] }, position: { x: 1000, y: 400 } },
  { id: 'portainer', type: 'tooltipNode', data: { label: 'portainer', description: nodeDescriptions['portainer'] }, position: { x: 1000, y: 500 } },
];

const baseInitialEdges = [
  { id: 'e-gnb-amf', source: 'gNB', target: 'AMF', label: 'N2', style: { stroke: '#4ade80' } },
  { id: 'e-gnb-upf', source: 'gNB', target: 'UPF', label: 'N3', animated: true, style: { stroke: '#4ade80' } },
  { id: 'e-amf-smf', source: 'AMF', target: 'SMF', label: 'N11', style: { stroke: '#4ade80' } },
  { id: 'e-amf-ausf', source: 'AMF', target: 'AUSF', label: 'N12', style: { stroke: '#4ade80' } },
  { id: 'e-amf-udm', source: 'AMF', target: 'UDM', label: 'N8', style: { stroke: '#4ade80' } },
  { id: 'e-amf-nssf', source: 'AMF', target: 'NSSF', label: 'N22', style: { stroke: '#4ade80' } },
  { id: 'e-smf-upf', source: 'SMF', target: 'UPF', label: 'N4', style: { stroke: '#4ade80' } },
  { id: 'e-smf-udm', source: 'SMF', target: 'UDM', label: 'N10', style: { stroke: '#4ade80' } },
  { id: 'e-smf-pcf', source: 'SMF', target: 'PCF', label: 'N7', style: { stroke: '#4ade80' } },
  { id: 'e-upf-int', source: 'UPF', target: 'Internet', label: 'N6', animated: true, style: { stroke: '#4ade80' } },
  { id: 'e-udm-udr', source: 'UDM', target: 'UDR', label: 'N21', style: { stroke: '#4ade80' } },
  { id: 'e-pcf-udr', source: 'PCF', target: 'UDR', label: 'N36', style: { stroke: '#4ade80' } },
  { id: 'e-web-mongo', source: 'webui', target: 'mongo', animated: true, style: { stroke: '#3b82f6' } },
  { id: 'e-graf-met', source: 'grafana', target: 'metrics', animated: true, style: { stroke: '#3b82f6' } },
];

const nodeStyleBase = {
  background: '#0a0a0a',
  color: '#4ade80',
  border: '2px solid #059669',
  borderRadius: '4px',
  padding: '10px',
  fontFamily: 'var(--font-mono)',
  fontSize: '12px',
  width: '80px',
  textAlign: 'center',
  boxShadow: '0 0 10px rgba(0, 255, 0, 0.1)',
};

function App() {
  const [viewMode, setViewMode] = useState('terminal');
  const [networkActive, setNetworkActive] = useState(false);
  const [logs, setLogs] = useState([]);
  const [status, setStatus] = useState({});
  const [imsi, setImsi] = useState('');
  const [subscribers, setSubscribers] = useState([]);
  const [envConfig, setEnvConfig] = useState({});
  const terminalRef = useRef(null);
  
  const nodeTypes = useMemo(() => ({ tooltipNode: TooltipNode }), []);

  const configFetched = useRef(false);

  useEffect(() => {
    const fetchConfig = async () => {
      if (configFetched.current) return;
      try {
        const res = await fetch('/api/network/config');
        if (res.ok) {
          const data = await res.json();
          setEnvConfig(data);
          configFetched.current = true;
        }
      } catch (e) {
        // silently ignore
      }
    };
    fetchConfig();

    const interval = setInterval(async () => {
      if (!configFetched.current) {
          fetchConfig();
      }
      try {
        const logRes = await fetch('/api/network/logs');
        const logData = await logRes.json();
        setLogs(logData.logs);

        const statusRes = await fetch('/api/network/status');
        const statusData = await statusRes.json();
        setStatus(statusData);

        if (statusData['gNB'] === 'running') {
            const subRes = await fetch('/api/subscribers');
            const subData = await subRes.json();
            setSubscribers(subData);
        }
      } catch (e) {
        // silently ignore polling errors
      }
    }, 2000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (terminalRef.current) {
      terminalRef.current.scrollTop = terminalRef.current.scrollHeight;
    }
  }, [logs]);

  const togglePower = async () => {
    const newState = !networkActive;
    setNetworkActive(newState);
    try {
      if (newState) {
        await fetch('/api/network/start', { method: 'POST' });
        setViewMode('terminal');
      } else {
        await fetch('/api/network/stop', { method: 'POST' });
      }
    } catch (e) {
      console.error(e);
    }
  };

  const addSubscriber = async () => {
    if (!imsi) return;
    await fetch('/api/subscribers', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ imsi })
    });
  };

  const delSubscriber = async () => {
    if (!imsi) return;
    await fetch(`/api/subscribers/${imsi}`, { method: 'DELETE' });
  };

  const listSubscribers = async () => {
    try {
      const res = await fetch('/api/subscribers');
      const data = await res.json();
      setSubscribers(data);
    } catch (e) {
      console.error(e);
    }
  };

  // Compute dynamic nodes and edges based on subscribers
  const dynamicNodes = [...baseInitialNodes];
  const dynamicEdges = [...baseInitialEdges];
  const ueBasePos = { x: 50, y: 250 };

  if (subscribers && subscribers.length > 0 && status['gNB'] === 'running' && status['UE'] === 'running') {
      subscribers.forEach((sub, idx) => {
          const ueId = `UE-${idx+1}`;
          dynamicNodes.push({
              id: ueId,
              type: 'tooltipNode',
              data: { 
                  label: ueId, 
                  description: nodeDescriptions['UE'],
                  subInfo: `IMSI: ${sub.imsi}`,
                  config: {
                      'Sim IMSI': envConfig['UE1_IMSI'] || '',
                      'Sim KI': envConfig['UE1_KI'] || ''
                  }
              },
              position: { x: ueBasePos.x, y: ueBasePos.y + (idx * 80) }
          });

          dynamicEdges.push({
              id: `e-ue-${idx+1}-gnb`,
              source: ueId,
              target: 'gNB',
              label: 'Uu',
              animated: true,
              style: { stroke: '#4ade80' }
          });
      });
  } else {
      const ueStatus = status['UE'] || 'not_found';
      dynamicNodes.push({
          id: 'UE',
          type: 'tooltipNode',
          data: { 
              label: 'UE', 
              description: nodeDescriptions['UE'],
              config: {
                  'Sim IMSI': envConfig['UE1_IMSI'] || '',
                  'Sim KI': envConfig['UE1_KI'] || ''
              }
          },
          position: ueBasePos
      });
      dynamicEdges.push({
          id: 'e-ue-gnb',
          source: 'UE',
          target: 'gNB',
          label: 'Uu',
          animated: false,
          style: { stroke: ueStatus === 'running' ? '#4ade80' : '#4b5563' }
      });
  }

  // Apply styling
  const styledNodes = dynamicNodes.map(node => {
    let s = status[node.id];
    if (node.id.startsWith('UE-')) {
        s = 'running';
    }

    let borderColor = '#059669';
    let boxShadow = '0 0 10px rgba(0, 255, 0, 0.1)';
    let color = '#4ade80';

    if (s === 'running') {
      borderColor = '#4ade80';
      boxShadow = '0 0 15px rgba(74,222,128,0.6)';
    } else if (s === 'exited' || s === 'down') {
      borderColor = '#ef4444';
      boxShadow = '0 0 15px rgba(239,68,68,0.6)';
      color = '#ef4444';
    } else if (s === 'not_found' || !s) {
      color = '#9ca3af';
      borderColor = '#4b5563';
    }

    let config = node.data.config || {};
    if (Object.keys(envConfig).length > 0 && !node.id.startsWith('UE')) {
      if (node.id === 'gNB') {
          config['Network (MCC-MNC)'] = `${envConfig['MCC'] || '001'}-${envConfig['MNC'] || '01'}`;
          config['LTE Band'] = `Band ${envConfig['LTE_BAND'] || '7'}`;
          config['Bandwidth'] = '10 MHz (50 PRB)';
      } else if (node.id === 'UPF') {
          config['IP'] = envConfig['UPF_IP'] || '';
          config['TunTap Mode'] = envConfig['UPF_TUNTAP_MODE'] || '';
      } else if (node.id === 'grafana') {
          config['IP'] = envConfig['GRAFANA_IP'] || '';
          config['User'] = envConfig['GRAFANA_USERNAME'] || '';
      } else if (node.id === 'portainer') {
          config['IP'] = envConfig['PORTAINER_IP'] || '';
      } else {
          const ipKey = `${node.id.toUpperCase()}_IP`;
          if (envConfig[ipKey]) config['IP'] = envConfig[ipKey];
      }
    }

    return {
      ...node,
      data: { ...node.data, config },
      style: { ...nodeStyleBase, color, border: `2px solid ${borderColor}`, boxShadow }
    };
  });

  return (
    <div className="dashboard">
      <div className="panel panel-left">
        <h2><Monitor size={20}/> 5G Node Visualizer / Logs</h2>
        {viewMode === 'terminal' ? (
          <div className="terminal-wrapper" ref={terminalRef}>
            {logs.map((log, i) => (
              <div key={i}>{log}</div>
            ))}
          </div>
        ) : (
          <div className="graph-container">
            <ReactFlow nodes={styledNodes} edges={dynamicEdges} nodeTypes={nodeTypes} fitView>
              <Background color="#002200" gap={16} />
              <Controls style={{ background: '#000', border: '1px solid #4ade80', fill: '#4ade80' }}/>
            </ReactFlow>
          </div>
        )}
      </div>

      <div className="panel panel-right">
        <h2><Server size={20}/> Control Center</h2>
        
        <button className={`btn ${networkActive ? 'btn-success' : 'btn-danger'}`} onClick={togglePower}>
          <Power size={18} /> {networkActive ? 'SYS ONLINE (HALT)' : 'SYS OFFLINE (BOOT)'}
        </button>

        <button className="btn" onClick={() => setViewMode(v => v === 'terminal' ? 'graph' : 'terminal')}>
          <Activity size={18} /> SWITCH DISPLAY
        </button>

        <div style={{ marginTop: '30px' }}>
          <h2><Users size={20}/> Subscriber Matrix</h2>
          <input 
            type="text" 
            className="input-field" 
            placeholder="IMSI (e.g. 001010000010001)" 
            value={imsi}
            onChange={e => setImsi(e.target.value)}
          />
          <button className="btn btn-primary" onClick={addSubscriber}>
            <UserPlus size={18} /> INJECT SUBSCRIBER
          </button>
          <button className="btn btn-danger" onClick={delSubscriber}>
            <Trash2 size={18} /> PURGE SUBSCRIBER
          </button>
          <button className="btn" onClick={listSubscribers}>
            <Users size={18} /> QUERY DATABASE
          </button>
        </div>

        {subscribers.length > 0 && (
          <div className="subscribers-list">
            {subscribers.map((sub, i) => (
              <div key={i} className="subscriber-item">
                {'>'} IMSI: {sub.imsi || 'Unknown'} <br/>
                {'>'} STATUS: ACTIVE
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
