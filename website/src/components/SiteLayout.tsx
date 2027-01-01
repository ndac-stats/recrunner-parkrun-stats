import { NavLink, Outlet } from 'react-router-dom';
import {
  Award,
  Footprints,
  Home,
  Menu,
  Search,
  BarChart3,
  ChevronDown,
  Shirt,
  Map,
} from 'lucide-react';
import { useState } from 'react';

export default function SiteLayout() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [statsOpen, setStatsOpen] = useState(false);

  const links = [
    { to: '/', label: 'Overview', icon: Home },
    { to: '/milestones', label: 'Milestones', icon: Award },
    { to: '/results', label: 'Results', icon: Search },
    { to: '/yellow-tops', label: 'Yellow Tops', icon: Shirt },
    { to: '/map', label: 'Map', icon: Map },
  ];

  const statisticsLinks = [
    { to: '/stats/attendance-streak', label: 'Attendance Streak' },
    { to: '/stats/average-finisher', label: 'Average Finisher' },
    { to: '/stats/average-location', label: 'Average Location' },
    { to: '/stats/event-distances', label: 'Event Distances' },
    { to: '/stats/p-index', label: 'P Index' },
    { to: '/stats/wilson-index-events', label: 'Wilson Index (Events)' },
  ];

  return <div className="app-shell">
    <header className="topbar">
      <NavLink to="/" className="brand">
        <span className="brand-mark">
          <Footprints size={23} />
        </span>
        <span>
          <b>NDAC</b> parkrun stats</span>
      </NavLink>

      <button
        className="menu-toggle"
        onClick={() => setMenuOpen(!menuOpen)}
        aria-label="Toggle navigation">
        <Menu />
      </button>

      <nav className={menuOpen ? 'nav open' : 'nav'}>
        {links.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            onClick={() => {
              setMenuOpen(false);
              setStatsOpen(false);
            }}
          >
            <Icon size={17} />
            {label}
          </NavLink>
        ))}

        {/* Statistics Dropdown */}
        <div className="nav-dropdown">
          <button
            className="dropdown-toggle"
            onClick={() => setStatsOpen(!statsOpen)}
            aria-expanded={statsOpen}
          >
            <BarChart3 size={17} />
            Statistics
            <ChevronDown
              size={15}
              className={statsOpen ? 'chevron rotated' : 'chevron'}
            />
          </button>

          {statsOpen && (
            <div className="dropdown-menu">
              {statisticsLinks.map(({ to, label }) => (
                <NavLink
                  key={to}
                  to={to}
                  onClick={() => {
                    setStatsOpen(false);
                    setMenuOpen(false);
                  }}
                >
                  {label}
                </NavLink>
              ))}
            </div>
          )}
        </div>
      </nav>
    </header>
    <main className="main"><Outlet /></main>
    <footer>NDAC parkrun statistics <span>·</span> Data refreshed from the results repository</footer>
  </div>;
}
