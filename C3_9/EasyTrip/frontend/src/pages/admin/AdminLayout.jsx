import { useState } from 'react'
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import {
  FiGrid, FiUsers, FiBookOpen, FiCreditCard, FiTag,
  FiPackage, FiBarChart2, FiLogOut, FiMenu, FiX, FiHome,
} from 'react-icons/fi'
import { MdFlight } from 'react-icons/md'
import './Admin.css'

const NAV = [
  { to: '/admin',           label: 'Dashboard',  icon: <FiGrid />,      exact: true },
  { to: '/admin/analytics', label: 'Analytics',  icon: <FiBarChart2 /> },
  { to: '/admin/users',     label: 'Users',      icon: <FiUsers /> },
  { to: '/admin/bookings',  label: 'Bookings',   icon: <FiBookOpen /> },
  { to: '/admin/payments',  label: 'Payments',   icon: <FiCreditCard /> },
  { to: '/admin/packages',  label: 'Packages',   icon: <FiPackage /> },
  { to: '/admin/promos',    label: 'Promo Codes', icon: <FiTag /> },
]

export default function AdminLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [sidebarOpen, setSidebarOpen] = useState(true)

  const handleLogout = async () => { await logout(); navigate('/') }

  return (
    <div className="admin-shell">
      {/* Sidebar */}
      <aside className={`admin-sidebar ${sidebarOpen ? '' : 'admin-sidebar--collapsed'}`}>
        <div className="admin-sidebar-header">
          <Link to="/" className="admin-logo">
            <MdFlight size={20} />
            {sidebarOpen && <span>EasyTrip</span>}
          </Link>
          <button className="admin-toggle" onClick={() => setSidebarOpen(p => !p)}>
            {sidebarOpen ? <FiX size={16} /> : <FiMenu size={16} />}
          </button>
        </div>

        <nav className="admin-nav">
          {NAV.map(item => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.exact}
              className={({ isActive }) => `admin-nav-item ${isActive ? 'admin-nav-item--active' : ''}`}
            >
              <span className="admin-nav-icon">{item.icon}</span>
              {sidebarOpen && <span>{item.label}</span>}
            </NavLink>
          ))}
        </nav>

        <div className="admin-sidebar-footer">
          <Link to="/" className="admin-nav-item">
            <span className="admin-nav-icon"><FiHome /></span>
            {sidebarOpen && <span>Back to Site</span>}
          </Link>
          <button className="admin-nav-item admin-nav-item--danger" onClick={handleLogout}>
            <span className="admin-nav-icon"><FiLogOut /></span>
            {sidebarOpen && <span>Logout</span>}
          </button>
        </div>
      </aside>

      {/* Main */}
      <div className="admin-main">
        <header className="admin-topbar">
          <h1 className="admin-page-title">Admin Panel</h1>
          <div className="admin-topbar-right">
            <div className="admin-user-badge">
              <div className="admin-avatar">{user?.username?.[0]?.toUpperCase()}</div>
              <div>
                <p className="admin-user-name">{user?.first_name || user?.username}</p>
                <p className="admin-user-role">Administrator</p>
              </div>
            </div>
            <button
              onClick={handleLogout}
              style={{
                display: 'flex', alignItems: 'center', gap: '0.4rem',
                background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.3)',
                color: '#f87171', borderRadius: 8, padding: '0.5rem 1rem',
                cursor: 'pointer', fontSize: '0.82rem', fontWeight: 600,
              }}
            >
              <FiLogOut size={14} /> Logout
            </button>
          </div>
        </header>
        <div className="admin-content">
          <Outlet />
        </div>
      </div>
    </div>
  )
}
