import { Activity, CheckCircle2, XCircle, AlertCircle } from 'lucide-react';
import { getStatusColor, getStatusBadge } from '../utils/severityColors';
import { formatTime } from '../utils/formatTime';

const AgentStatusCard = ({ agent }) => {
  const status = agent?.status || 'offline';
  const isOnline = status.toLowerCase() === 'online' || status.toLowerCase() === 'active';

  const getStatusIcon = () => {
    if (isOnline) {
      return <CheckCircle2 className="w-5 h-5 text-cyber-green" />;
    } else if (status.toLowerCase() === 'warning') {
      return <AlertCircle className="w-5 h-5 text-cyber-yellow" />;
    } else {
      return <XCircle className="w-5 h-5 text-cyber-red" />;
    }
  };

  return (
    <div className="bg-cyber-darker/60 backdrop-blur-xl border border-cyber-gray/30 rounded-2xl p-6 hover:border-cyber-cyan/50 hover:shadow-neon transition-all duration-300">
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-cyber-cyan/20 rounded-lg">
            <Activity className="w-5 h-5 text-cyber-cyan" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-white">{agent?.name || 'Unknown Agent'}</h3>
            <p className="text-sm text-cyber-gray">{agent?.type || 'Agent'}</p>
          </div>
        </div>
        {getStatusIcon()}
      </div>

      <div className="space-y-3">
        {/* Status Badge */}
        <div className="flex items-center gap-2">
          <span className={`px-3 py-1 rounded-lg text-xs font-medium ${getStatusBadge(status)}`}>
            {status.toUpperCase()}
          </span>
          {isOnline && (
            <span className="w-2 h-2 bg-cyber-green rounded-full animate-pulse"></span>
          )}
        </div>

        {/* Stats */}
        <div className="grid grid-cols-2 gap-3 pt-3 border-t border-cyber-gray/20">
          <div>
            <p className="text-xs text-cyber-gray mb-1">Packets Processed</p>
            <p className="text-lg font-bold text-white">
              {agent?.packets_processed || agent?.packets_analyzed || 0}
            </p>
          </div>
          <div>
            <p className="text-xs text-cyber-gray mb-1">Performance</p>
            <p className="text-lg font-bold text-cyber-green">
              {agent?.performance_score || 'N/A'}
            </p>
          </div>
        </div>

        {/* Current Task */}
        {agent?.current_task && (
          <div className="pt-3 border-t border-cyber-gray/20">
            <p className="text-xs text-cyber-gray mb-1">Current Task</p>
            <p className="text-sm text-white">{agent.current_task}</p>
          </div>
        )}

        {/* Last Update */}
        <div className="pt-2">
          <p className="text-xs text-cyber-gray">
            Last update: {formatTime(agent?.last_update || agent?.timestamp)}
          </p>
        </div>
      </div>
    </div>
  );
};

export default AgentStatusCard;

