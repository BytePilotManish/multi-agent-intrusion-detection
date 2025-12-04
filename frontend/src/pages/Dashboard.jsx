import { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, BarChart, Bar, Legend } from 'recharts';
import { useWebSocket } from '../hooks/useWebSocket';
import { useApi } from '../hooks/useApi';
import Card from '../components/Card';
import GaugeChart from '../components/GaugeChart';
import ThreatTable from '../components/ThreatTable';
import { formatTime } from '../utils/formatTime';
import { Activity, Shield, AlertTriangle, TrendingUp } from 'lucide-react';

const Dashboard = () => {
  const [trafficData, setTrafficData] = useState([]);
  const [threats, setThreats] = useState([]);
  const [stats, setStats] = useState({
    packetsPerSecond: 0,
    activeAgents: 4,
    detectedAttacks: 0,
    modelAccuracy: 95.2,
  });
  const [attacksInitialized, setAttacksInitialized] = useState(false);

  // Fetch initial data
  const { data: threatsData } = useApi('/threats/latest', { interval: 5000 });
  const { data: agentData } = useApi('/agents/status', { interval: 10000 });
  const { data: attacksTodayData } = useApi('/stats/attacks-today', { interval: 30000 }); // Check every 30 seconds
  const { data: analyticsData } = useApi('/analytics/statistics?days=7', { interval: 60000 }); // Check every minute

  // Initialize attacks today count from API - always use API as source of truth
  // This runs whenever attacksTodayData changes, ensuring correct count on navigation
  useEffect(() => {
    if (attacksTodayData && attacksTodayData.count !== undefined) {
      setStats((prev) => {
        // Always use the API count as the base - it's the source of truth
        // This ensures correct count when navigating back to the page
        const apiCount = attacksTodayData.count;
        // Always update to API count - it's the authoritative source
        return { ...prev, detectedAttacks: apiCount };
      });
      setAttacksInitialized(true);
    }
  }, [attacksTodayData]);

  // WebSocket connection for real-time updates
  // Only increment if we've initialized from API to avoid resetting to 1
  const { lastMessage, isConnected } = useWebSocket('ws://localhost:8000/ws/events', {
    onMessage: (data) => {
      if (data.type === 'THREAT_DETECTED') {
        setThreats((prev) => [data, ...prev].slice(0, 20));
        // Only increment if we've initialized from API
        // This prevents the counter from starting at 1 when navigating back
        if (attacksInitialized) {
          setStats((prev) => ({
            ...prev,
            detectedAttacks: prev.detectedAttacks + 1,
          }));
        }
      }
    },
  });

  useEffect(() => {
    if (threatsData) {
      setThreats(threatsData.slice(0, 20));
    }
  }, [threatsData]);

  useEffect(() => {
    if (agentData) {
      const active = agentData.filter((a) => a.status === 'online' || a.status === 'active').length;
      setStats((prev) => ({ ...prev, activeAgents: active }));
    }
  }, [agentData]);

  // Simulate traffic data
  useEffect(() => {
    const interval = setInterval(() => {
      const now = new Date();
      const newData = {
        time: now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' }),
        packets: Math.floor(Math.random() * 100) + 50,
      };

      setTrafficData((prev) => {
        const updated = [...prev, newData];
        return updated.slice(-10); // Keep last 10 data points
      });

      setStats((prev) => ({
        ...prev,
        packetsPerSecond: newData.packets,
      }));
    }, 1000);

    return () => clearInterval(interval);
  }, []);

  // Calculate average threat score
  const avgThreatScore = threats.length > 0
    ? threats.reduce((sum, t) => sum + (t.severity || t.threat_score || 0), 0) / threats.length
    : 0;

  const statCards = [
    {
      icon: Activity,
      label: 'Packets/sec',
      value: stats.packetsPerSecond,
      color: 'text-cyber-cyan',
    },
    {
      icon: Shield,
      label: 'Active Agents',
      value: `${stats.activeAgents}/4`,
      color: 'text-cyber-green',
    },
    {
      icon: AlertTriangle,
      label: 'Attacks Today',
      value: stats.detectedAttacks,
      color: 'text-cyber-red',
    },
    {
      icon: TrendingUp,
      label: 'Model Accuracy',
      value: `${stats.modelAccuracy}%`,
      color: 'text-cyber-yellow',
    },
  ];

  return (
    <div className="p-8 space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white mb-2">Security Operations Center</h1>
        <p className="text-cyber-gray">
          Real-time threat monitoring and response
          {isConnected && (
            <span className="ml-2 inline-flex items-center gap-1">
              <span className="w-2 h-2 bg-cyber-green rounded-full animate-pulse"></span>
              <span className="text-cyber-green text-sm">Live</span>
            </span>
          )}
        </p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((stat, index) => {
          const Icon = stat.icon;
          return (
            <Card key={index} glow>
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-cyber-gray mb-1">{stat.label}</p>
                  <p className={`text-2xl font-bold ${stat.color}`}>{stat.value}</p>
                </div>
                <div className={`p-3 rounded-xl bg-${stat.color.replace('text-', '')}/20`}>
                  <Icon className={`w-6 h-6 ${stat.color}`} />
                </div>
              </div>
            </Card>
          );
        })}
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Traffic Graph */}
        <div className="lg:col-span-2">
          <Card>
            <h3 className="text-lg font-bold text-white mb-4">Network Traffic (Last 10 Minutes)</h3>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={trafficData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#3A3F47" />
                <XAxis dataKey="time" stroke="#3A3F47" />
                <YAxis stroke="#3A3F47" />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1A1F25',
                    border: '1px solid #3A3F47',
                    borderRadius: '8px',
                  }}
                />
                <Line
                  type="monotone"
                  dataKey="packets"
                  stroke="#00E5FF"
                  strokeWidth={2}
                  dot={{ fill: '#00E5FF', r: 4 }}
                  activeDot={{ r: 6 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </Card>
        </div>

        {/* Threat Gauge */}
        <div>
          <Card>
            <h3 className="text-lg font-bold text-white mb-4 text-center">Threat Severity</h3>
            <GaugeChart value={avgThreatScore} max={10} label="Average Threat Level" />
          </Card>
        </div>
      </div>

      {/* Analytics Section */}
      {analyticsData && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Attack Types Distribution */}
          <Card>
            <h3 className="text-lg font-bold text-white mb-4">Attack Types (Last 7 Days)</h3>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={analyticsData.attack_types || []}
                  dataKey="count"
                  nameKey="type"
                  cx="50%"
                  cy="50%"
                  outerRadius={80}
                  label={({ type, count }) => `${type}: ${count}`}
                >
                  {analyticsData.attack_types?.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={['#00E5FF', '#FF6B6B', '#4ECDC4', '#FFE66D', '#95E1D3'][index % 5]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1A1F25',
                    border: '1px solid #3A3F47',
                    borderRadius: '8px',
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </Card>

          {/* Severity Distribution */}
          <Card>
            <h3 className="text-lg font-bold text-white mb-4">Severity Distribution (Last 7 Days)</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={analyticsData.severity_distribution || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#3A3F47" />
                <XAxis dataKey="severity" stroke="#3A3F47" />
                <YAxis stroke="#3A3F47" />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1A1F25',
                    border: '1px solid #3A3F47',
                    borderRadius: '8px',
                  }}
                />
                <Bar dataKey="count" fill="#00E5FF" />
              </BarChart>
            </ResponsiveContainer>
          </Card>

          {/* Daily Attack Trends */}
          <Card>
            <h3 className="text-lg font-bold text-white mb-4">Daily Attack Trends (Last 7 Days)</h3>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={analyticsData.daily_attacks || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#3A3F47" />
                <XAxis dataKey="date" stroke="#3A3F47" />
                <YAxis stroke="#3A3F47" />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1A1F25',
                    border: '1px solid #3A3F47',
                    borderRadius: '8px',
                  }}
                />
                <Line
                  type="monotone"
                  dataKey="count"
                  stroke="#FF6B6B"
                  strokeWidth={2}
                  dot={{ fill: '#FF6B6B', r: 4 }}
                  activeDot={{ r: 6 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </Card>

          {/* Top Attacking IPs */}
          <Card>
            <h3 className="text-lg font-bold text-white mb-4">Top Attacking IPs (Last 7 Days)</h3>
            <div className="space-y-2">
              {analyticsData.top_ips && analyticsData.top_ips.length > 0 ? (
                analyticsData.top_ips.map((ipData, index) => (
                  <div key={index} className="flex items-center justify-between p-3 bg-cyber-dark/30 rounded-lg">
                    <div className="flex items-center gap-3">
                      <span className="text-cyber-gray text-sm">#{index + 1}</span>
                      <span className="text-white font-mono text-sm">{ipData.ip}</span>
                    </div>
                    <span className="text-cyber-red font-bold">{ipData.count} attacks</span>
                  </div>
                ))
              ) : (
                <p className="text-cyber-gray text-center py-8">No attack data available</p>
              )}
            </div>
          </Card>
        </div>
      )}

      {/* Threats Table */}
      <ThreatTable threats={threats} title="Recent Threat Detections" />
    </div>
  );
};

export default Dashboard;

