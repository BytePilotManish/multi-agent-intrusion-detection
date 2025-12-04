import { formatTime, formatFullTime } from '../utils/formatTime';
import { getSeverityBg, getSeverityLabel } from '../utils/severityColors';
import { ArrowUpDown } from 'lucide-react';
import { useState } from 'react';

const ThreatTable = ({ threats = [], title = 'Recent Threats' }) => {
  const [sortBy, setSortBy] = useState('timestamp');
  const [sortOrder, setSortOrder] = useState('desc');

  const sortedThreats = [...threats].sort((a, b) => {
    let aVal = a[sortBy];
    let bVal = b[sortBy];

    if (sortBy === 'timestamp') {
      aVal = new Date(aVal).getTime();
      bVal = new Date(bVal).getTime();
    }

    if (sortOrder === 'asc') {
      return aVal > bVal ? 1 : -1;
    } else {
      return aVal < bVal ? 1 : -1;
    }
  });

  const handleSort = (column) => {
    if (sortBy === column) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(column);
      setSortOrder('desc');
    }
  };

  return (
    <div className="bg-cyber-darker/60 backdrop-blur-xl border border-cyber-gray/30 rounded-2xl overflow-hidden">
      <div className="p-6 border-b border-cyber-gray/30">
        <h3 className="text-lg font-bold text-white">{title}</h3>
      </div>
      
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-cyber-dark/50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase tracking-wider">
                <button
                  onClick={() => handleSort('timestamp')}
                  className="flex items-center gap-1 hover:text-white transition-colors"
                >
                  Time
                  <ArrowUpDown className="w-3 h-3" />
                </button>
              </th>
              <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase tracking-wider">
                IP Address
              </th>
              <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase tracking-wider">
                <button
                  onClick={() => handleSort('severity')}
                  className="flex items-center gap-1 hover:text-white transition-colors"
                >
                  Severity
                  <ArrowUpDown className="w-3 h-3" />
                </button>
              </th>
              <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase tracking-wider">
                Type
              </th>
              <th className="px-6 py-3 text-left text-xs font-semibold text-cyber-gray uppercase tracking-wider">
                Action
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-cyber-gray/20">
            {sortedThreats.length === 0 ? (
              <tr>
                <td colSpan="5" className="px-6 py-8 text-center text-cyber-gray">
                  No threats detected
                </td>
              </tr>
            ) : (
              sortedThreats.map((threat, index) => (
                <tr
                  key={index}
                  className="hover:bg-cyber-gray/10 transition-colors"
                >
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-cyber-gray">
                    {formatTime(threat.timestamp)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className="text-sm font-mono text-white">{threat.ip}</span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span
                      className={`
                        inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium
                        ${getSeverityBg(threat.severity || threat.threat_score || 0)}
                      `}
                    >
                      {getSeverityLabel(threat.severity || threat.threat_score || 0)} ({threat.severity || threat.threat_score || 0}/10)
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-cyber-gray">
                    {threat.event_type || 'Threat Detected'}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-cyber-cyan">
                    {threat.action || 'Monitoring'}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default ThreatTable;

