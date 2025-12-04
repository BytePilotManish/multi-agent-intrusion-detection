import { useState, useEffect, useRef } from 'react';
import { Copy, Search, Download, Play, Pause } from 'lucide-react';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/cjs/styles/prism';

const LogViewer = ({ logs = [], autoScroll = true }) => {
  const [filteredLogs, setFilteredLogs] = useState(logs);
  const [searchTerm, setSearchTerm] = useState('');
  const [isAutoScroll, setIsAutoScroll] = useState(autoScroll);
  const logEndRef = useRef(null);

  useEffect(() => {
    if (searchTerm) {
      setFilteredLogs(
        logs.filter((log) =>
          JSON.stringify(log).toLowerCase().includes(searchTerm.toLowerCase())
        )
      );
    } else {
      setFilteredLogs(logs);
    }
  }, [searchTerm, logs]);

  useEffect(() => {
    if (isAutoScroll && logEndRef.current) {
      logEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [filteredLogs, isAutoScroll]);

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
  };

  const getLogLevelColor = (level) => {
    switch (level?.toUpperCase()) {
      case 'ERROR':
        return 'text-cyber-red border-cyber-red/30';
      case 'WARNING':
        return 'text-cyber-yellow border-cyber-yellow/30';
      case 'INFO':
        return 'text-cyber-cyan border-cyber-cyan/30';
      default:
        return 'text-cyber-gray border-cyber-gray/30';
    }
  };

  return (
    <div className="bg-cyber-darker/60 backdrop-blur-xl border border-cyber-gray/30 rounded-2xl overflow-hidden h-full flex flex-col">
      {/* Header */}
      <div className="p-4 border-b border-cyber-gray/30 flex items-center justify-between">
        <h3 className="text-lg font-bold text-white">System Logs</h3>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setIsAutoScroll(!isAutoScroll)}
            className={`p-2 rounded-lg transition-all ${
              isAutoScroll
                ? 'bg-cyber-cyan/20 text-cyber-cyan'
                : 'bg-cyber-gray/20 text-cyber-gray hover:text-white'
            }`}
          >
            {isAutoScroll ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
          </button>
          <button className="p-2 rounded-lg bg-cyber-gray/20 text-cyber-gray hover:text-white transition-all">
            <Download className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Search */}
      <div className="p-4 border-b border-cyber-gray/30">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-cyber-gray" />
          <input
            type="text"
            placeholder="Search logs..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-10 pr-4 py-2 bg-cyber-dark/50 border border-cyber-gray/30 rounded-lg text-white placeholder-cyber-gray focus:outline-none focus:border-cyber-cyan/50 focus:ring-1 focus:ring-cyber-cyan/30"
          />
        </div>
      </div>

      {/* Logs */}
      <div className="flex-1 overflow-y-auto p-4 space-y-2">
        {filteredLogs.length === 0 ? (
          <div className="text-center text-cyber-gray py-8">No logs available</div>
        ) : (
          filteredLogs.map((log, index) => (
            <div
              key={index}
              className={`
                p-4 rounded-lg border bg-cyber-dark/30
                ${getLogLevelColor(log.level)}
                transition-all hover:bg-cyber-dark/50
              `}
            >
              <div className="flex items-start justify-between mb-2">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-medium px-2 py-0.5 rounded">
                    {log.level || 'INFO'}
                  </span>
                  <span className="text-xs text-cyber-gray">{log.timestamp}</span>
                </div>
                <button
                  onClick={() => copyToClipboard(JSON.stringify(log, null, 2))}
                  className="p-1 text-cyber-gray hover:text-white transition-colors"
                >
                  <Copy className="w-3 h-3" />
                </button>
              </div>
              <div className="text-sm text-white font-mono">
                <SyntaxHighlighter
                  language="json"
                  style={vscDarkPlus}
                  customStyle={{
                    margin: 0,
                    padding: 0,
                    background: 'transparent',
                    fontSize: '12px',
                  }}
                >
                  {JSON.stringify(log, null, 2)}
                </SyntaxHighlighter>
              </div>
            </div>
          ))
        )}
        <div ref={logEndRef} />
      </div>
    </div>
  );
};

export default LogViewer;

