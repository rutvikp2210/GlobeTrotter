import { useState, useEffect } from 'react'
import { adminAPI } from '../../api/admin'
import { FiFilter } from 'react-icons/fi'
import toast from 'react-hot-toast'

const STATUS_CLASS  = { SUCCESS:'ab-success', FAILED:'ab-danger', PENDING:'ab-warning', REFUNDED:'ab-info' }
const METHOD_COLORS = { CARD:'#6366f1', UPI:'#10b981', NET_BANKING:'#06b6d4', WALLET:'#f59e0b', EMI:'#8b5cf6' }

export default function AdminPayments() {
  const [payments, setPayments] = useState([])
  const [loading, setLoading]   = useState(true)
  const [filters, setFilters]   = useState({ status:'', method:'' })

  const load = async () => {
    setLoading(true)
    try {
      const params = {}
      if (filters.status) params.status = filters.status
      if (filters.method) params.method = filters.method
      const r = await adminAPI.getPayments(params)
      setPayments(r.data.results || r.data || [])
    } catch { toast.error('Failed to load payments') }
    finally { setLoading(false) }
  }

  useEffect(() => { load() }, [])

  const totalRevenue = payments.filter(p => p.status === 'SUCCESS').reduce((s, p) => s + Number(p.amount), 0)

  return (
    <div>
      <div style={{ display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:'1.25rem', flexWrap:'wrap', gap:'0.75rem' }}>
        <h2 style={{ color:'#e2e8f0', margin:0 }}>💳 Payments</h2>
        <div style={{ display:'flex', gap:'0.5rem' }}>
          <select className="admin-input" style={{ width:'auto' }} value={filters.status}
            onChange={e => setFilters(p => ({ ...p, status: e.target.value }))}>
            <option value="">All Status</option>
            {['SUCCESS','FAILED','PENDING','REFUNDED'].map(s => <option key={s}>{s}</option>)}
          </select>
          <select className="admin-input" style={{ width:'auto' }} value={filters.method}
            onChange={e => setFilters(p => ({ ...p, method: e.target.value }))}>
            <option value="">All Methods</option>
            {['CARD','UPI','NET_BANKING','WALLET','EMI'].map(m => <option key={m}>{m}</option>)}
          </select>
          <button className="ab ab-info" style={{ cursor:'pointer', border:'none', padding:'0.5rem 1rem' }} onClick={load}>
            <FiFilter size={12} /> Apply
          </button>
        </div>
      </div>

      {/* Summary */}
      <div style={{ display:'grid', gridTemplateColumns:'repeat(3,1fr)', gap:'1rem', marginBottom:'1.25rem' }}>
        <div className="admin-stat-card">
          <div className="admin-stat-label">Total Transactions</div>
          <div className="admin-stat-value">{payments.length}</div>
        </div>
        <div className="admin-stat-card">
          <div className="admin-stat-label">Successful Revenue</div>
          <div className="admin-stat-value" style={{ color:'#10b981', fontSize:'1.3rem' }}>
            ₹{totalRevenue.toLocaleString('en-IN')}
          </div>
        </div>
        <div className="admin-stat-card">
          <div className="admin-stat-label">Success Rate</div>
          <div className="admin-stat-value" style={{ color:'#6366f1' }}>
            {payments.length ? Math.round(payments.filter(p => p.status === 'SUCCESS').length / payments.length * 100) : 0}%
          </div>
        </div>
      </div>

      <div className="admin-card">
        <div className="admin-table-wrap">
          <table className="admin-table">
            <thead><tr>
              <th>Transaction ID</th><th>User</th><th>Amount</th>
              <th>Method</th><th>Status</th><th>Date</th>
            </tr></thead>
            <tbody>
              {loading
                ? <tr><td colSpan={6} style={{ textAlign:'center', padding:'2rem', color:'#64748b' }}>Loading...</td></tr>
                : payments.map(p => (
                  <tr key={p.id}>
                    <td style={{ fontFamily:'monospace', fontSize:'0.72rem' }}>{p.transaction_id || '—'}</td>
                    <td>{typeof p.user === 'object' ? p.user?.username : p.user}</td>
                    <td style={{ fontWeight:600, color:'#10b981' }}>₹{Number(p.amount).toLocaleString('en-IN')}</td>
                    <td>
                      <span className="ab" style={{ background:`${METHOD_COLORS[p.payment_method]}22`, color:METHOD_COLORS[p.payment_method], border:`1px solid ${METHOD_COLORS[p.payment_method]}44` }}>
                        {p.payment_method}
                      </span>
                    </td>
                    <td><span className={`ab ${STATUS_CLASS[p.status] || 'ab-gray'}`}>{p.status}</span></td>
                    <td>{new Date(p.created_at).toLocaleDateString('en-IN', { day:'numeric', month:'short', year:'numeric' })}</td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
