import { useApi } from '../hooks/useApi';
import AgentStatusCard from '../components/AgentStatusCard';
import Card from '../components/Card';
import { Activity, Shield, Network, Brain } from 'lucide-react';

const Agents = () => {
  const { data: agentsData, loading } = useApi('/agents/status', { interval: 5000 });

  // Default agents if API doesn't return data
  const currentTimestamp = new Date().toISOString();
  const defaultAgents = [
    {
      name: 'Detection Agent',
      type: 'Detection',
      status: 'online',
      packets_processed: 0,
      performance_score: '98%',
      current_task: 'Analyzing network traffic',
      last_update: currentTimestamp,
    },
    {
      name: 'Response Agent',
      type: 'Response',
      status: 'online',
      packets_processed: 0,
      performance_score: '95%',
      current_task: 'Monitoring for threats',
      last_update: currentTimestamp,
    },
    {
      name: 'Coordinator Agent',
      type: 'Coordination',
      status: 'online',
      packets_processed: 0,
      performance_score: '99%',
      current_task: 'Orchestrating responses',
      last_update: currentTimestamp,
    },
    {
      name: 'Learning Agent',
      type: 'Learning',
      status: 'online',
      packets_processed: 0,
      performance_score: '92%',
      current_task: 'Collecting samples',
      last_update: currentTimestamp,
    },
  ];

  const agents = agentsData || defaultAgents;

  const agentIcons = {
    Detection: Activity,
    Response: Shield,
    Coordination: Network,
    Learning: Brain,
  };

  return (
    <div className="p-8 space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white mb-2">Agent Status</h1>
        <p className="text-cyber-gray">Monitor and manage IDS agents</p>
      </div>

      {/* Agents Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {agents.map((agent, index) => {
          const Icon = agentIcons[agent.type] || Activity;
          return (
            <div key={index}>
              <AgentStatusCard agent={agent} />
            </div>
          );
        })}
      </div>

      {/* System Overview */}
      <Card>
        <h3 className="text-lg font-bold text-white mb-4">System Overview</h3>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="p-4 bg-cyber-dark/30 rounded-lg">
            <p className="text-sm text-cyber-gray mb-1">Total Agents</p>
            <p className="text-2xl font-bold text-white">{agents.length}</p>
          </div>
          <div className="p-4 bg-cyber-dark/30 rounded-lg">
            <p className="text-sm text-cyber-gray mb-1">Online Agents</p>
            <p className="text-2xl font-bold text-cyber-green">
              {agents.filter((a) => a.status === 'online' || a.status === 'active').length}
            </p>
          </div>
          <div className="p-4 bg-cyber-dark/30 rounded-lg">
            <p className="text-sm text-cyber-gray mb-1">Total Packets</p>
            <p className="text-2xl font-bold text-cyber-cyan">
              {agents.reduce((sum, a) => sum + (a.packets_processed || a.packets_analyzed || 0), 0)}
            </p>
          </div>
          <div className="p-4 bg-cyber-dark/30 rounded-lg">
            <p className="text-sm text-cyber-gray mb-1">Avg Performance</p>
            <p className="text-2xl font-bold text-cyber-yellow">
              {agents.length > 0
                ? Math.round(
                    agents.reduce((sum, a) => {
                      const perf = parseFloat(a.performance_score) || 0;
                      return sum + perf;
                    }, 0) / agents.length
                  )
                : 0}
              %
            </p>
          </div>
        </div>
      </Card>
    </div>
  );
};

export default Agents;

