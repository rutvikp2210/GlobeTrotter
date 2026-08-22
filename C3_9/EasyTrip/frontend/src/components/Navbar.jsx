import { useState, useEffect, useRef } from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { notificationsAPI } from '../api'
import {
  FiMenu, FiX, FiUser, FiLogOut, FiBookOpen,
  FiBell, FiCreditCard, FiChevronDown, FiMapPin
} from 'react-icons/fi'
import { MdFlight, MdHotel, MdTrain, MdDirectionsBus } from 'react-icons/md'
import { BsSun } from 'react-icons/bs'
import './Navbar.css'

export default function Navbar() {
  const { user, isAuthenticated, logout } = useAuth()
  const navigate = useNavigate()
  const [menuOpen, setMenuOpen] = useState(false)
  const [userMenuOpen, setUserMenuOpen] = useState(false)
  const [scrolled, setScrolled] = useState(false)
  const [notifCount, setNotifCount] = useState(0)
  const userMenuRef = useRef(null)

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20)
    window.addEventListener('scroll', onScroll)
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  useEffect(() => {
    if (isAuthenticated) {
      notificationsAPI.list()
        .then(r => setNotifCount((r.data.results || r.data || []).filter(n => !n.is_read).length))
        .catch(() => {})
    }
  }, [isAuthenticated])

  useEffect(() => {
    const handler = (e) => {
      if (userMenuRef.current && !userMenuRef.current.contains(e.target)) {
        setUserMenuOpen(false)
      }
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  const handleLogout = async () => {
    await logout()
    setUserMenuOpen(false)
    navigate('/')
  }

  const navLinks = [
    { to: '/flights', label: 'Flights', icon: <MdFlight /> },
    { to: '/hotels', label: 'Hotels', icon: <MdHotel /> },
    { to: '/trains', label: 'Trains', icon: <MdTrain /> },
    { to: '/buses', label: 'Buses', icon: <MdDirectionsBus /> },
    { to: '/holidays', label: 'Holidays', icon: <BsSun /> },
    { to: '/itinerary', label: 'Itinerary', icon: <FiMapPin /> },
  ]

  return (
    <header className={`navbar ${scrolled ? 'navbar--scrolled' : ''}`}>
      <nav className="navbar__inner container">
        {/* Logo */}
        <Link to="/" className="navbar__logo">
          <div className="logo-icon">✈</div>
          <span>EasyTrip</span>
        </Link>

        {/* Desktop Nav Links */}
        <div className="navbar__links">
          {navLinks.map(link => (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) => `navbar__link ${isActive ? 'navbar__link--active' : ''}`}
            >
              {link.icon}
              {link.label}
            </NavLink>
          ))}
        </div>

        {/* Right section */}
        <div className="navbar__right">
          {isAuthenticated ? (
            <div className="user-section" ref={userMenuRef}>
              <button className="notif-btn" onClick={() => navigate('/profile')}>
                <FiBell size={18} />
                {notifCount > 0 && <span className="notif-badge">{notifCount}</span>}
              </button>
              <button
                className="user-btn"
                onClick={() => setUserMenuOpen(!userMenuOpen)}
              >
                <div className="user-avatar">
                  {user?.username?.[0]?.toUpperCase() || 'U'}
                </div>
                <span className="user-name">{user?.first_name || user?.username}</span>
                <FiChevronDown size={14} className={`chevron ${userMenuOpen ? 'rotated' : ''}`} />
              </button>

              {userMenuOpen && (
                <div className="user-dropdown animate-fadeIn">
                  <div className="dropdown-header">
                    <div className="dropdown-avatar">{user?.username?.[0]?.toUpperCase()}</div>
                    <div>
                      <p className="dropdown-name">{user?.first_name} {user?.last_name}</p>
                      <p className="dropdown-email">{user?.email}</p>
                    </div>
                  </div>
                  <div className="divider" />
                  <Link to="/profile" className="dropdown-item" onClick={() => setUserMenuOpen(false)}>
                    <FiUser size={16} /> My Profile
                  </Link>
                  <Link to="/my-bookings" className="dropdown-item" onClick={() => setUserMenuOpen(false)}>
                    <FiBookOpen size={16} /> My Bookings
                  </Link>
                  <Link to="/itinerary" className="dropdown-item" onClick={() => setUserMenuOpen(false)}>
                    <FiMapPin size={16} /> My Trips
                  </Link>
                  <Link to="/profile" className="dropdown-item" onClick={() => setUserMenuOpen(false)}>
                    <FiCreditCard size={16} /> Wallet
                  </Link>
                  <div className="divider" />
                  {user?.is_staff && (
                    <Link to="/admin" className="dropdown-item" onClick={() => setUserMenuOpen(false)}
                      style={{ color: '#818cf8' }}>
                      🛡 Admin Panel
                    </Link>
                  )}
                  <div className="divider" />
                  <button className="dropdown-item dropdown-item--danger" onClick={handleLogout}>
                    <FiLogOut size={16} /> Sign Out
                  </button>
                </div>
              )}
            </div>
          ) : (
            <div className="auth-buttons">
              <Link to="/admin/login" className="btn btn-outline btn-sm" style={{ borderColor: '#818cf8', color: '#818cf8' }}>🛡 Admin</Link>
              <Link to="/login" className="btn btn-outline btn-sm">Login</Link>
              <Link to="/register" className="btn btn-primary btn-sm">Sign Up</Link>
            </div>
          )}

          {/* Mobile hamburger */}
          <button className="hamburger" onClick={() => setMenuOpen(!menuOpen)}>
            {menuOpen ? <FiX size={22} /> : <FiMenu size={22} />}
          </button>
        </div>
      </nav>

      {/* Mobile menu */}
      {menuOpen && (
        <div className="mobile-menu animate-fadeIn">
          {navLinks.map(link => (
            <NavLink
              key={link.to}
              to={link.to}
              className="mobile-link"
              onClick={() => setMenuOpen(false)}
            >
              {link.icon} {link.label}
            </NavLink>
          ))}
          <div className="divider" />
          {isAuthenticated ? (
            <>
              <Link to="/profile" className="mobile-link" onClick={() => setMenuOpen(false)}>
                <FiUser /> Profile
              </Link>
              <Link to="/my-bookings" className="mobile-link" onClick={() => setMenuOpen(false)}>
                <FiBookOpen /> My Bookings
              </Link>
              <Link to="/itinerary" className="mobile-link" onClick={() => setMenuOpen(false)}>
                <FiMapPin /> My Trips
              </Link>
              <button className="mobile-link mobile-link--danger" onClick={handleLogout}>
                <FiLogOut /> Sign Out
              </button>
            </>
          ) : (
            <div className="mobile-auth">
              <Link to="/login" className="btn btn-outline" onClick={() => setMenuOpen(false)}>Login</Link>
              <Link to="/register" className="btn btn-primary" onClick={() => setMenuOpen(false)}>Sign Up</Link>
            </div>
          )}
        </div>
      )}
    </header>
  )
}
