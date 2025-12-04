import { useState, useEffect, useContext } from 'react';
import { useApi } from '../hooks/useApi';
import { useWebSocket } from '../hooks/useWebSocket';
import { AuthContext } from '../context/AuthContext';
import Card from '../components/Card';
import { formatFullTime } from '../utils/formatTime';
import { getSeverityBg, getSeverityLabel } from '../utils/severityColors';
import { Filter, Download, CheckCircle2, XCircle, MessageSquare, Eye } from 'lucide-react';
import axios from 'axios';

const Alerts = () => {
  const { user } = useContext(AuthContext);
  const [alerts, setAlerts] = useState([]);
  const [filteredAlerts, setFilteredAlerts] = useState([]);
  const [selectedAlert, setSelectedAlert] = useState(null);
  const [showCommentModal, setShowCommentModal] = useState(false);
  const [comment, setComment] = useState('');
  const [filters, setFilters] = useState({
    severity: 'all',
    date: '',
    ip: '',
    status: 'all',
  });

  // WebSocket for real-time alerts
  const { lastMessage } = useWebSocket('ws://localhost:8000/ws/events', {
    onMessage: (data) => {
      if (data.type === 'THREAT_DETECTED' || data.type === 'ALERT') {
        setAlerts((prev) => [data, ...prev]);
      }
    },
  });

  // Fetch alerts from API
  const { data: alertsData } = useApi('/alerts', { interval: 5000 });

  useEffect(() => {
    if (alertsData) {
      setAlerts(alertsData);
    }
  }, [alertsData]);

  // Apply filters
  useEffect(() => {
    let filtered = [...alerts];

    if (filters.severity !== 'all') {
      const severityMap = { low: [0, 4], medium: [4, 6], high: [6, 8], critical: [8, 10] };
      const [min, max] = severityMap[filters.severity];
      filtered = filtered.filter(
        (alert) =>
          (alert.severity || alert.threat_score || 0) >= min &&
          (alert.severity || alert.threat_score || 0) < max
      );
    }

    if (filters.ip) {
      filtered = filtered.filter((alert) =>
        alert.ip?.toLowerCase().includes(filters.ip.toLowerCase())
      );
    }

    if (filters.date) {
      filtered = filtered.filter((alert) => {
        const alertDate = new Date(alert.timestamp).toDateString();
        const filterDate = new Date(filters.date).toDateString();
        return alertDate === filterDate;
      });
    }

    if (filters.status !== 'all') {
      filtered = filtered.filter((alert) => (alert.status || 'new') === filters.status);
    }

    setFilteredAlerts(filtered);
  }, [alerts, filters]);

  const handleUpdateAlert = async (alertId, status, comments = '') => {
    try {
      await axios.post(`http://localhost:8000/api/alerts/${alertId}/update?username=${user?.username || 'admin'}`, {
        status,
        comments: comments || undefined
      });
      // Refresh alerts
      const response = await axios.get('http://localhost:8000/api/alerts');
      setAlerts(response.data);
      setShowCommentModal(false);
      setSelectedAlert(null);
      setComment('');
    } catch (error) {
      console.error('Error updating alert:', error);
      alert('Failed to update alert');
    }
  };

  const handleExportCSV = async () => {
    try {
      const params = new URLSearchParams();
      if (filters.severity !== 'all') params.append('severity', filters.severity);
      if (filters.ip) params.append('ip', filters.ip);
      
      const response = await axios.get(`http://localhost:8000/api/alerts/export/csv?${params.toString()}`, {
        responseType: 'blob'
      });
      
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `alerts_export_${new Date().toISOString().split('T')[0]}.csv`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (error) {
      console.error('Error exporting CSV:', error);
      alert('Failed to export alerts');
    }
  };

  const getStatusBadge = (status) => {
    const statusMap = {
      'new': { label: 'New', color: 'bg-cyber-red/20 text-cyber-red border-cyber-red/50' },
      'reviewed': { label: 'Reviewed', color: 'bg-cyber-yellow/20 text-cyber-yellow border-cyber-yellow/50' },
      'resolved': { label: 'Resolved', color: 'bg-cyber-green/20 text-cyber-green border-cyber-green/50' },
      'false_positive': { label: 'False Positive', color: 'bg-cyber-gray/20 text-cyber-gray border-cyber-gray/50' }
    };
    const statusInfo = statusMap[status] || statusMap['new'];
    return (
      <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border ${statusInfo.color}`}>
        {statusInfo.label}
      </span>
    );
  };

  return (
    <div className="p-8 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">Security Alerts</h1>
          <p className="text-cyber-gray">Real-time threat alerts and incident response</p>
        </div>
        <button 
          onClick={handleExportCSV}
          className="flex items-center gap-2 px-4 py-2 bg-cyber-cyan/20 text-cyber-cyan rounded-lg hover:bg-cyber-cyan/30 transition-all"
        >
          <Download className="w-4 h-4" />
          Export CSV
        </button>
      </div>

      {/* Filters */}
      <Card>
        <div className="flex items-center gap-4">
          <Filter className="w-5 h-5 text-cyber-gray" />
          <div className="flex-1 grid grid-cols-1 md:grid-cols-4 gap-4">
            <select
              value={filters.severity}
              onChange={(e) => setFilters({ ...filters, severity: e.target.value })}
              className="px-4 py-2 bg-cyber-dark/50 border border-cyber-gray/30 rounded-lg text-white focus:outline-none focus:border-cyber-cyan/50"
            >
              <option value="all">All Severities</option>
              <option value="low">Low (0-4)</option>
              <option value="medium">Medium (4-6)</option>
              <option value="high">High (6-8)</option>
              <option value="critical">Critical (8-10)</option>
            </select>

            <select
              value={filters.status}
              onChange={(e) => setFilters({ ...filters, status: e.target.value })}
              className="px-4 py-2 bg-cyber-dark/50 border border-cyber-gray/30 rounded-lg text-white focus:outline-none focus:border-cyber-cyan/50"
            >
              <option value="all">All Statuses</option>
              <option value="new">New</option>
              <option value="reviewed">Reviewed</option>
              <option value="resolved">Resolved</option>
              <option value="false_positive">False Positive</option>
            </select>

            <input
              type="date"
              value={filters.date}
              onChange={(e) => setFilters({ ...filters, date: e.target.value })}
              className="px-4 py-2 bg-cyber-dark/50 border border-cyber-gray/30 rounded-lg text-white focus:outline-none focus:border-cyber-cyan/50"
            />

            <input
              type="text"
              placeholder="Filter by IP..."
              value={filters.ip}
              onChange={(e) => setFilters({ ...filters, ip: e.target.value })}
              className="px-4 py-2 bg-cyber-dark/50 border border-cyber-gray/30 rounded-lg text-white placeholder-cyber-gray focus:outline-none focus:border-cyber-cyan/50"
            />
          </div>
        </div>
      </Card>

      {/* Alerts Table */}
      <Card className="p-0 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-cyber-dark/50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase">
                  Severity
                </th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase">
                  IP Address
                </th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase">
                  Attack Type
                </th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase">
                  Confidence
                </th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase">
                  Action Taken
                </th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase">
                  Timestamp
                </th>
                <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-cyber-gray/20">
              {filteredAlerts.length === 0 ? (
                <tr>
                  <td colSpan="8" className="px-6 py-8 text-center text-cyber-gray">
                    No alerts found
                  </td>
                </tr>
              ) : (
                filteredAlerts.map((alert, index) => {
                  const severity = alert.severity || alert.threat_score || 0;
                  const status = alert.status || 'new';
                  return (
                    <tr key={alert.id || index} className="hover:bg-cyber-gray/10 transition-colors">
                      <td className="px-6 py-4 whitespace-nowrap">
                        {getStatusBadge(status)}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getSeverityBg(severity)}`}>
                          {getSeverityLabel(severity)}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="text-sm font-mono text-white">{alert.ip}</span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-cyber-gray">
                        {alert.event_type || alert.attack_type || 'Unknown'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="text-sm text-white">
                          {((alert.model_confidence || alert.anomaly_confidence || 0) * 100).toFixed(1)}%
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="text-sm text-cyber-cyan">{alert.action || 'Monitoring'}</span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-cyber-gray">
                        {formatFullTime(alert.timestamp)}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="flex items-center gap-2">
                          {status === 'new' && (
                            <>
                              <button
                                onClick={() => {
                                  setSelectedAlert(alert);
                                  setShowCommentModal(true);
                                }}
                                className="p-1.5 text-cyber-yellow hover:bg-cyber-yellow/20 rounded transition-all"
                                title="Review"
                              >
                                <Eye className="w-4 h-4" />
                              </button>
                              <button
                                onClick={() => handleUpdateAlert(alert.id, 'reviewed')}
                                className="p-1.5 text-cyber-green hover:bg-cyber-green/20 rounded transition-all"
                                title="Mark as Reviewed"
                              >
                                <CheckCircle2 className="w-4 h-4" />
                              </button>
                              <button
                                onClick={() => {
                                  setSelectedAlert(alert);
                                  setComment('');
                                  setShowCommentModal(true);
                                }}
                                className="p-1.5 text-cyber-cyan hover:bg-cyber-cyan/20 rounded transition-all"
                                title="Add Comment"
                              >
                                <MessageSquare className="w-4 h-4" />
                              </button>
                            </>
                          )}
                          {status === 'reviewed' && (
                            <>
                              <button
                                onClick={() => handleUpdateAlert(alert.id, 'resolved')}
                                className="p-1.5 text-cyber-green hover:bg-cyber-green/20 rounded transition-all"
                                title="Resolve"
                              >
                                <CheckCircle2 className="w-4 h-4" />
                              </button>
                              <button
                                onClick={() => handleUpdateAlert(alert.id, 'false_positive')}
                                className="p-1.5 text-cyber-gray hover:bg-cyber-gray/20 rounded transition-all"
                                title="Mark as False Positive"
                              >
                                <XCircle className="w-4 h-4" />
                              </button>
                            </>
                          )}
                        </div>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </Card>

      {/* Comment Modal */}
      {showCommentModal && selectedAlert && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="bg-cyber-dark border border-cyber-gray/30 rounded-2xl p-6 max-w-md w-full mx-4">
            <h3 className="text-xl font-bold text-white mb-4">Update Alert</h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-cyber-gray mb-2">Comment (optional)</label>
                <textarea
                  value={comment}
                  onChange={(e) => setComment(e.target.value)}
                  className="w-full px-4 py-2 bg-cyber-darker/60 border border-cyber-gray/30 rounded-lg text-white focus:outline-none focus:border-cyber-cyan/50"
                  rows="3"
                  placeholder="Add a comment..."
                />
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => handleUpdateAlert(selectedAlert.id, 'reviewed', comment)}
                  className="flex-1 px-4 py-2 bg-cyber-yellow/20 text-cyber-yellow rounded-lg hover:bg-cyber-yellow/30 transition-all"
                >
                  Mark as Reviewed
                </button>
                <button
                  onClick={() => handleUpdateAlert(selectedAlert.id, 'resolved', comment)}
                  className="flex-1 px-4 py-2 bg-cyber-green/20 text-cyber-green rounded-lg hover:bg-cyber-green/30 transition-all"
                >
                  Resolve
                </button>
                <button
                  onClick={() => {
                    setShowCommentModal(false);
                    setSelectedAlert(null);
                    setComment('');
                  }}
                  className="px-4 py-2 bg-cyber-gray/20 text-cyber-gray rounded-lg hover:bg-cyber-gray/30 transition-all"
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Alerts;

