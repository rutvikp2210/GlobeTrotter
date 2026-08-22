import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { adminAPI } from '../../api/admin'
import { FiUsers, FiBookOpen, FiCreditCard, FiPackage, FiArrowRight } from 'react-icons/fi'
import { MdFlight, MdHotel, MdTrain, MdDirectionsBus } from 'react-icons/md'
import { BsSun } from 'react-icons/bs'
import './Admin.css'

const STATUS_CLASS = { CONFIRMED:'ab-success', PENDING:'ab-warning', CANCELLED:'ab-danger', COMPLETED:'ab-info' }
const TYPE_ICONS = { FLIGHT:<MdFlight/>, HOTEL:<MdHotel/>, TRAIN:<MdTrain/>, BUS:<MdDirectionsBus/>, HOLIDAY:<BsSun/> }

export default function AdminDashboard() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    adminAPI.getDashboard()
      .then(r => setData(r.data))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div style={{ textAlign: 'center', padding: '3rem', color: '#64748b' }}><div className="spinner" />Loading...</div>
  if (!data) return <div style={{ color: '#ef4444', padding: '2rem' }}>Failed to load dashboard</div>

  const { stats, status_breakdown, type_breakdown, daily_revenue, recent_bookings, recent_users } = data
  const maxRev = Math.max(...daily_revenue.map(d => d.revenue), 1)

  const STAT_CARDS = [
    { label: 'Total Users',      value: stats.total_users,                     icon: '👥', sub: 'registered',          color: '#6366f1' },
    { label: 'Total Bookings',   value: stats.total_bookings,                  icon: '📋', sub: `${stats.today_bookings} today`, color: '#06b6d4' },
    { label: 'Total Revenue',    value: `₹${(stats.total_revenue/100000).toFixed(1)}L`, icon: '💰', sub: `₹${stats.today_revenue.toLocaleString('en-IN')} today`, color: '#10b981' },
    { label: 'Active Packages',  value: stats.active_packages,                 icon: '🏖️', sub: 'holiday packages',      color: '#f59e0b' },
    { label: "Today's Bookings", value: stats.today_bookings,                  icon: '📅', sub: 'past 24 hours',         color: '#8b5cf6' },
    { label: 'Week Revenue',     value: `₹${Number(stats.week_revenue).toLocaleString('en-IN')}`, icon: '📈', sub: 'last 7 days', color: '#ef4444' },
  ]

  return (
    <div>
      <h2 style={{ marginBottom: '1.25rem', color: '#e2e8f0' }}>Dashboard Overview</h2>

      {/* Stat Cards */}
      <div className="admin-stats-grid">
        {STAT_CARDS.map(s => (
          <div key={s.label} className="admin-stat-card">
            <div className="admin-stat-icon">{s.icon}</div>
            <div className="admin-stat-label">{s.label}</div>
            <div className="admin-stat-value" style={{ color: s.color }}>{s.value}</div>
            <div className="admin-stat-sub">{s.sub}</div>
          </div>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.25rem', marginBottom: '1.25rem' }}>
        {/* Revenue Chart */}
        <div className="admin-card">
          <div className="admin-card-header">
            <span className="admin-card-title">📊 Revenue Last 7 Days</span>
          </div>
          <div className="chart-bars">
            {daily_revenue.map(d => (
              <div key={d.date} className="chart-bar-col">
                <div className="chart-bar" style={{ height: `${Math.max(6, (d.revenue / maxRev) * 100)}px` }}
                  title={`₹${d.revenue.toLocaleString('en-IN')}`} />
                <span className="chart-bar-label">{d.date}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Breakdown */}
        <div className="admin-card">
          <div className="admin-card-header"><span className="admin-card-title">🗂 Booking Types</span></div>
          <div style={{ padding: '1rem 1.25rem', display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
            {Object.entries(type_breakdown).map(([type, count]) => (
              <div key={type} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.85rem', color: '#94a3b8' }}>
                  {TYPE_ICONS[type]} {type}
                </span>
                <span style={{ fontWeight: 700, color: '#e2e8f0' }}>{count}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Status Breakdown */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', gap: '0.75rem', marginBottom: '1.25rem' }}>
        {Object.entries(status_breakdown).map(([s, c]) => (
          <div key={s} className="admin-stat-card" style={{ padding: '0.875rem' }}>
            <div className="admin-stat-label">{s}</div>
            <div className="admin-stat-value" style={{ fontSize: '1.4rem' }}>{c}</div>
          </div>
        ))}
      </div>

      {/* Recent Bookings */}
      <div className="admin-card" style={{ marginBottom: '1.25rem' }}>
        <div className="admin-card-header">
          <span className="admin-card-title">🕒 Recent Bookings</span>
          <Link to="/admin/bookings" className="ab ab-info" style={{ textDecoration: 'none' }}>
            View All <FiArrowRight size={11} />
          </Link>
        </div>
        <div className="admin-table-wrap">
          <table className="admin-table">
            <thead><tr>
              <th>Booking ID</th><th>User</th><th>Type</th>
              <th>Amount</th><th>Status</th><th>Date</th>
            </tr></thead>
            <tbody>
              {recent_bookings.map(b => (
                <tr key={b.booking_id}>
                  <td style={{ fontFamily: 'monospace', fontSize: '0.78rem' }}>{b.booking_id}</td>
                  <td>{b.user}</td>
                  <td><span style={{ display: 'flex', alignItems: 'center', gap: 4 }}>{TYPE_ICONS[b.booking_type]} {b.booking_type}</span></td>
                  <td>₹{Number(b.final_amount).toLocaleString('en-IN')}</td>
                  <td><span className={`ab ${STATUS_CLASS[b.status] || 'ab-gray'}`}>{b.status}</span></td>
                  <td>{new Date(b.created_at).toLocaleDateString('en-IN', { day:'numeric', month:'short' })}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Recent Users */}
      <div className="admin-card">
        <div className="admin-card-header">
          <span className="admin-card-title">👤 Recent Signups</span>
          <Link to="/admin/users" className="ab ab-info" style={{ textDecoration: 'none' }}>View All <FiArrowRight size={11} /></Link>
        </div>
        <div className="admin-table-wrap">
          <table className="admin-table">
            <thead><tr><th>Username</th><th>Email</th><th>Wallet</th><th>Verified</th><th>Joined</th></tr></thead>
            <tbody>
              {recent_users.map(u => (
                <tr key={u.id}>
                  <td style={{ fontWeight: 600 }}>{u.username}</td>
                  <td>{u.email}</td>
                  <td>₹{Number(u.mmt_wallet_balance).toLocaleString('en-IN')}</td>
                  <td><span className={`ab ${u.is_verified ? 'ab-success' : 'ab-gray'}`}>{u.is_verified ? 'Yes' : 'No'}</span></td>
                  <td>{new Date(u.date_joined).toLocaleDateString('en-IN', { day:'numeric', month:'short', year:'numeric' })}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
