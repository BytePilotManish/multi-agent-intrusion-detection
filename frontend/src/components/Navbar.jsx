import { useState } from 'react';
import { Search, Bell, User, LogOut } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';

const Navbar = ({ alertCount = 0 }) => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [showProfileMenu, setShowProfileMenu] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="fixed top-0 left-64 right-0 h-16 bg-cyber-darker/80 backdrop-blur-xl border-b border-cyber-gray/30 z-40">
      <div className="flex items-center justify-between h-full px-6">
        {/* Search */}
        <div className="flex-1 max-w-md">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-cyber-gray" />
            <input
              type="text"
              placeholder="Search threats, IPs, agents..."
              className="w-full pl-10 pr-4 py-2 bg-cyber-dark/50 border border-cyber-gray/30 rounded-lg text-white placeholder-cyber-gray focus:outline-none focus:border-cyber-cyan/50 focus:ring-1 focus:ring-cyber-cyan/30 transition-all"
            />
          </div>
        </div>

        {/* Right Side */}
        <div className="flex items-center gap-4">
          {/* Alerts Bell */}
          <div className="relative">
            <button 
              onClick={() => navigate('/alerts')}
              className="relative p-2 text-cyber-gray hover:text-white transition-colors cursor-pointer group"
              title="View Alerts"
            >
              <Bell className="w-5 h-5 group-hover:scale-110 transition-transform" />
              {alertCount > 0 && (
                <>
                  <span className="absolute top-1 right-1 w-2 h-2 bg-cyber-red rounded-full animate-pulse pointer-events-none"></span>
                  <span className="absolute -top-1 -right-1 px-1.5 py-0.5 text-xs font-bold text-white bg-cyber-red rounded-full min-w-[18px] text-center pointer-events-none z-10">
                    {alertCount > 99 ? '99+' : alertCount}
                  </span>
                </>
              )}
            </button>
          </div>

          {/* Profile Menu */}
          <div className="relative">
            <button
              onClick={() => setShowProfileMenu(!showProfileMenu)}
              className="flex items-center gap-2 px-3 py-2 rounded-lg bg-cyber-gray/20 hover:bg-cyber-gray/30 transition-all"
            >
              <div className="w-8 h-8 rounded-full bg-cyber-cyan/20 flex items-center justify-center">
                <User className="w-4 h-4 text-cyber-cyan" />
              </div>
              <span className="text-sm font-medium text-white">
                {user?.username || 'Admin'}
              </span>
            </button>

            {showProfileMenu && (
              <div className="absolute right-0 mt-2 w-48 bg-cyber-darker border border-cyber-gray/30 rounded-xl shadow-2xl overflow-hidden">
                <div className="p-3 border-b border-cyber-gray/30">
                  <p className="text-sm font-medium text-white">{user?.username || 'Admin'}</p>
                  <p className="text-xs text-cyber-gray">Security Analyst</p>
                </div>
                <button
                  onClick={handleLogout}
                  className="w-full flex items-center gap-2 px-4 py-2 text-sm text-cyber-gray hover:text-white hover:bg-cyber-gray/20 transition-all"
                >
                  <LogOut className="w-4 h-4" />
                  Logout
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Navbar;

