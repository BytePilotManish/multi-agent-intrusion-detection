/**
 * Get color based on severity score (0-10)
 */
export const getSeverityColor = (severity) => {
  if (severity >= 8) return 'text-cyber-red';
  if (severity >= 6) return 'text-cyber-yellow';
  if (severity >= 4) return 'text-cyber-cyan';
  return 'text-cyber-green';
};

/**
 * Get background color for severity badge
 */
export const getSeverityBg = (severity) => {
  if (severity >= 8) return 'bg-cyber-red/20 border-cyber-red/50';
  if (severity >= 6) return 'bg-cyber-yellow/20 border-cyber-yellow/50';
  if (severity >= 4) return 'bg-cyber-cyan/20 border-cyber-cyan/50';
  return 'bg-cyber-green/20 border-cyber-green/50';
};

/**
 * Get severity label
 */
export const getSeverityLabel = (severity) => {
  if (severity >= 8) return 'Critical';
  if (severity >= 6) return 'High';
  if (severity >= 4) return 'Medium';
  return 'Low';
};

/**
 * Get status color
 */
export const getStatusColor = (status) => {
  switch (status?.toLowerCase()) {
    case 'online':
    case 'active':
    case 'running':
      return 'text-cyber-green';
    case 'offline':
    case 'inactive':
    case 'stopped':
      return 'text-cyber-red';
    case 'warning':
    case 'degraded':
      return 'text-cyber-yellow';
    default:
      return 'text-cyber-gray';
  }
};

/**
 * Get status badge color
 */
export const getStatusBadge = (status) => {
  switch (status?.toLowerCase()) {
    case 'online':
    case 'active':
    case 'running':
      return 'bg-cyber-green/20 border-cyber-green/50';
    case 'offline':
    case 'inactive':
    case 'stopped':
      return 'bg-cyber-red/20 border-cyber-red/50';
    case 'warning':
    case 'degraded':
      return 'bg-cyber-yellow/20 border-cyber-yellow/50';
    default:
      return 'bg-cyber-gray/20 border-cyber-gray/50';
  }
};

