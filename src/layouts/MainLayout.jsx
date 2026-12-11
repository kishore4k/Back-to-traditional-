import { Link, useLocation } from 'react-router-dom';
import './MainLayout.css';

export default function MainLayout({ children }) {
  const location = useLocation();

  const isActive = (path) => {
    return location.pathname === path || location.pathname.startsWith(path + '/');
  };

  return (
    <div className="main-layout">
      <nav className="main-nav">
        <div className="nav-container">
          <Link to="/" className="logo">
            BACK TO TRADITIONAL
          </Link>
          
          <div className="nav-links">
            <Link to="/" className={isActive('/') && location.pathname === '/' ? 'active' : ''}>
              Home
            </Link>
            <Link to="/crafts" className={isActive('/crafts') ? 'active' : ''}>
              Explore Crafts
            </Link>
            <Link to="/learning" className={isActive('/learning') ? 'active' : ''}>
              Learning
            </Link>
            <Link to="/about" className={isActive('/about') ? 'active' : ''}>
              About
            </Link>
          </div>
        </div>
      </nav>

      <main className="main-content">
        {children}
      </main>

      <footer className="main-footer">
        <div className="footer-container">
          <p className="footer-text">
            Back to Traditional © 2026 - Preserving Knowledge, Connecting Generations
          </p>
        </div>
      </footer>
    </div>
  );
}
