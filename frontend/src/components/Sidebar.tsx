import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useAppDispatch, useAppSelector } from '../hooks/useRedux';
import { logout } from '../store/slices/authSlice';

export const Sidebar: React.FC = () => {
  const dispatch = useAppDispatch();
  const location = useLocation();
  const sidebarOpen = useAppSelector(state => state.ui.sidebarOpen);

  const isActive = (path: string) => location.pathname === path;

  return (
    <aside className={`${sidebarOpen ? 'w-64' : 'w-20'} bg-gray-900 dark:bg-black text-white transition-all duration-300 flex flex-col`}>
      <nav className="flex-1 p-4 space-y-2">
        <NavLink
          to="/"
          icon="📊"
          label="Dashboard"
          active={isActive('/')}
          collapsed={!sidebarOpen}
        />
        <NavLink
          to="/predictions"
          icon="🔮"
          label="Predictions"
          active={isActive('/predictions')}
          collapsed={!sidebarOpen}
        />
        <NavLink
          to="/models"
          icon="🤖"
          label="Models"
          active={isActive('/models')}
          collapsed={!sidebarOpen}
        />
        <NavLink
          to="/watchlist"
          icon="⭐"
          label="Watchlist"
          active={isActive('/watchlist')}
          collapsed={!sidebarOpen}
        />
      </nav>

      <div className="border-t border-gray-800 p-4 space-y-2">
        <NavLink
          to="/settings"
          icon="⚙️"
          label="Settings"
          active={isActive('/settings')}
          collapsed={!sidebarOpen}
        />
        <button
          onClick={() => dispatch(logout())}
          className="w-full flex items-center space-x-3 px-4 py-2 rounded-lg text-gray-300 hover:bg-gray-800 transition-colors"
        >
          <span className="text-xl">🚪</span>
          {sidebarOpen && <span>Logout</span>}
        </button>
      </div>
    </aside>
  );
};

interface NavLinkProps {
  to: string;
  icon: string;
  label: string;
  active: boolean;
  collapsed: boolean;
}

const NavLink: React.FC<NavLinkProps> = ({ to, icon, label, active, collapsed }) => {
  return (
    <Link
      to={to}
      className={`flex items-center space-x-3 px-4 py-2 rounded-lg transition-colors ${
        active
          ? 'bg-blue-600 text-white'
          : 'text-gray-300 hover:bg-gray-800'
      }`}
    >
      <span className="text-xl">{icon}</span>
      {!collapsed && <span>{label}</span>}
    </Link>
  );
};

export default Sidebar;
