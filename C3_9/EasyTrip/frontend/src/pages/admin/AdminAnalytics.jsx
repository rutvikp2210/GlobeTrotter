import { useState, useEffect } from 'react'
import { adminAPI } from '../../api/admin'
import toast from 'react-hot-toast'

const METHOD_COLORS = { CARD:'#6366f1', UPI:'#10b981', NET_BANKING:'#06b6d4', WALLET:'#f59e0b', EMI:'#8b5cf6' }

export default function AdminAnalytics() {
  const [data, setData]     = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    adminAPI.getAnalytics()
      .then(r => setData(r.data))
      .catch(() => toast.error('Failed to load analytics'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div style={{ textAlign:'center', padding:'3rem', color:'#64748b' }}>Loading analytics...</div>
  if (!data) return null

  const maxMonthlyRev = Math.max(...data.monthly_revenue.map(m => m.revenue), 1)
  const maxUserGrowth = Math.max(...data.user_growth.map(u => u.users), 1)

  return (
    <div>
      <h2 style={{ color:'#e2e8f0', marginBottom:'1.25rem' }}>📈 Analytics</h2>

      {/* KPIs */}
      <div style={{ display:'grid', gridTemplateColumns:'repeat(3,1fr)', gap:'1rem', marginBottom:'1.5rem' }}>
        <div className="admin-stat-card">
          <div className="admin-stat-label">Total Revenue</div>
          <div className="admin-stat-value" style={{ color:'#10b981', fontSize:'1.4rem' }}>₹{Number(data.total_revenue).toLocaleString('en-IN')}</div>
        </div>
        <div className="admin-stat-card">
          <div className="admin-stat-label">Avg Booking Value</div>
          <div className="admin-stat-value" style={{ color:'#6366f1' }}>₹{Math.round(data.avg_booking_value).toLocaleString('en-IN')}</div>
        </div>
        <div className="admin-stat-card">
          <div className="admin-stat-label">Confirmation Rate</div>
          <div className="admin-stat-value" style={{ color:'#f59e0b' }}>{data.confirmed_rate}%</div>
        </div>
      </div>

      <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:'1.25rem', marginBottom:'1.25rem' }}>
        {/* Monthly Revenue */}
        <div className="admin-card">
          <div className="admin-card-header"><span className="admin-card-title">📊 Monthly Revenue (6 months)</span></div>
          <div className="chart-bars">
            {data.monthly_revenue.map(m => (
              <div key={m.month} className="chart-bar-col">
                <div className="chart-bar" style={{ height:`${Math.max(6, (m.revenue/maxMonthlyRev)*100)}px`, background:'linear-gradient(180deg,#10b981,#059669)' }}
                  title={`₹${m.revenue.toLocaleString('en-IN')}`} />
                <span className="chart-bar-label">{m.month.slice(0,3)}</span>
              </div>
            ))}
          </div>
          <div style={{ padding:'0 1.25rem 1rem', display:'grid', gridTemplateColumns:'repeat(3,1fr)', gap:'0.5rem' }}>
            {data.monthly_revenue.slice(-3).map(m => (
              <div key={m.month} style={{ fontSize:'0.75rem', color:'#94a3b8' }}>
                <p style={{ margin:0, fontWeight:600, color:'#e2e8f0' }}>{m.month}</p>
                <p style={{ margin:0 }}>₹{(m.revenue/1000).toFixed(1)}K</p>
                <p style={{ margin:0 }}>{m.bookings} bookings</p>
              </div>
            ))}
          </div>
        </div>

        {/* User Growth */}
        <div className="admin-card">
          <div className="admin-card-header"><span className="admin-card-title">👥 New Users (7 days)</span></div>
          <div className="chart-bars">
            {data.user_growth.map(u => (
              <div key={u.date} className="chart-bar-col">
                <div className="chart-bar" style={{ height:`${Math.max(6, (u.users/Math.max(maxUserGrowth,1))*100)}px`, background:'linear-gradient(180deg,#6366f1,#4f46e5)' }}
                  title={`${u.users} users`} />
                <span className="chart-bar-label">{u.date}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:'1.25rem' }}>
        {/* Payment Methods */}
        <div className="admin-card">
          <div className="admin-card-header"><span className="admin-card-title">💳 Payment Methods</span></div>
          <div style={{ padding:'1rem 1.25rem', display:'flex', flexDirection:'column', gap:'0.6rem' }}>
            {Object.entries(data.payment_methods).map(([method, count]) => (
              <div key={method} style={{ display:'flex', justifyContent:'space-between', alignItems:'center' }}>
                <span className="ab" style={{ background:`${METHOD_COLORS[method]}22`, color:METHOD_COLORS[method] }}>{method}</span>
                <span style={{ fontWeight:700, color:'#e2e8f0' }}>{count} transactions</span>
              </div>
            ))}
          </div>
        </div>

        {/* Top Destinations */}
        <div className="admin-card">
          <div className="admin-card-header"><span className="admin-card-title">📍 Top Destinations</span></div>
          <div style={{ padding:'1rem 1.25rem', display:'flex', flexDirection:'column', gap:'0.6rem' }}>
            {data.top_destinations.length === 0
              ? <p style={{ color:'#64748b', fontSize:'0.85rem' }}>No booking data yet</p>
              : data.top_destinations.map((d, i) => (
                <div key={i} style={{ display:'flex', justifyContent:'space-between', alignItems:'center' }}>
                  <span style={{ color:'#94a3b8', fontSize:'0.85rem' }}>
                    {i === 0 ? '🥇' : i === 1 ? '🥈' : i === 2 ? '🥉' : `${i+1}.`} {d.package__destination}
                  </span>
                  <span style={{ fontWeight:700, color:'#e2e8f0' }}>{d.count} bookings</span>
                </div>
              ))}
          </div>
        </div>
      </div>
    </div>
  )
}
