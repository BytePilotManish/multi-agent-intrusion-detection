import { Link, useLocation } from 'react-router-dom';
import { 
  LayoutDashboard, 
  AlertTriangle, 
  Network, 
  FileText, 
  Settings,
  Shield,
  Users
} from 'lucide-react';

const menuItems = [
  { path: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { path: '/alerts', icon: AlertTriangle, label: 'Alerts' },
  { path: '/agents', icon: Network, label: 'Agents' },
  { path: '/logs', icon: FileText, label: 'Logs' },
  { path: '/users', icon: Users, label: 'Users' },
  { path: '/settings', icon: Settings, label: 'Settings' },
];

const Sidebar = () => {
  const location = useLocation();

  return (
    <div className="fixed left-0 top-0 h-full w-64 bg-cyber-darker/80 backdrop-blur-xl border-r border-cyber-gray/30 z-50">
      <div className="flex flex-col h-full">
        {/* Logo */}
        <div className="p-6 border-b border-cyber-gray/30">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-cyber-cyan/20 rounded-lg">
              <Shield className="w-6 h-6 text-cyber-cyan" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-white">IDS SOC</h1>
              <p className="text-xs text-cyber-gray">Security Operations</p>
            </div>
          </div>
        </div>

        {/* Menu Items */}
        <nav className="flex-1 p-4 space-y-2">
          {menuItems.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname === item.path;
            
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`
                  flex items-center gap-3 px-4 py-3 rounded-xl
                  transition-all duration-300
                  ${isActive 
                    ? 'bg-cyber-cyan/20 text-cyber-cyan border border-cyber-cyan/30 shadow-neon' 
                    : 'text-cyber-gray hover:text-white hover:bg-cyber-gray/20'
                  }
                `}
              >
                <Icon className="w-5 h-5" />
                <span className="font-medium">{item.label}</span>
              </Link>
            );
          })}
        </nav>

        {/* Footer */}
        <div className="p-4 border-t border-cyber-gray/30">
          <div className="px-4 py-2 text-xs text-cyber-gray">
            <p>Version 1.0.0</p>
            <p className="mt-1">© 2025 IDS System</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Sidebar;

