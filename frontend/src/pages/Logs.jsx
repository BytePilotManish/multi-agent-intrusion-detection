import { useState, useEffect } from 'react';
import { useApi } from '../hooks/useApi';
import LogViewer from '../components/LogViewer';

const Logs = () => {
  const [logs, setLogs] = useState([]);
  const { data: logsData } = useApi('/logs', { interval: 3000 });

  useEffect(() => {
    if (logsData) {
      // Transform API logs to match LogViewer format
      const transformedLogs = Array.isArray(logsData)
        ? logsData.map((log) => ({
            level: log.level || 'INFO',
            timestamp: log.timestamp || new Date().toISOString(),
            message: log.message || JSON.stringify(log),
            ...log,
          }))
        : [];
      setLogs(transformedLogs);
    }
  }, [logsData]);

  // Simulate logs if API doesn't return data
  useEffect(() => {
    if (logs.length === 0) {
      const simulatedLogs = [
        {
          level: 'INFO',
          timestamp: new Date().toISOString(),
          message: 'System initialized',
          source: 'main',
        },
        {
          level: 'INFO',
          timestamp: new Date(Date.now() - 60000).toISOString(),
          message: 'All agents started successfully',
          source: 'coordinator',
        },
        {
          level: 'WARNING',
          timestamp: new Date(Date.now() - 120000).toISOString(),
          message: 'Threat detected from 192.168.1.100',
          source: 'detection_agent',
        },
      ];
      setLogs(simulatedLogs);
    }
  }, []);

  return (
    <div className="p-8 h-[calc(100vh-8rem)]">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-white mb-2">System Logs</h1>
        <p className="text-cyber-gray">Real-time system logs and events</p>
      </div>
      <div className="h-full">
        <LogViewer logs={logs} autoScroll={true} />
      </div>
    </div>
  );
};

export default Logs;

