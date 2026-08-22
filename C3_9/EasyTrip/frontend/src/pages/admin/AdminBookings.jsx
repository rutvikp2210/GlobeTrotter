import { useState, useEffect } from 'react'
import { adminAPI } from '../../api/admin'
import { FiSearch, FiFilter } from 'react-icons/fi'
import { MdFlight, MdHotel, MdTrain, MdDirectionsBus } from 'react-icons/md'
import { BsSun } from 'react-icons/bs'
import toast from 'react-hot-toast'

const STATUS_CLASS = { CONFIRMED:'ab-success', PENDING:'ab-warning', CANCELLED:'ab-danger', COMPLETED:'ab-info' }
const TYPE_ICONS   = { FLIGHT:<MdFlight/>, HOTEL:<MdHotel/>, TRAIN:<MdTrain/>, BUS:<MdDirectionsBus/>, HOLIDAY:<BsSun/> }

export default function AdminBookings() {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading]   = useState(true)
  const [filters, setFilters]   = useState({ q:'', status:'', type:'' })
  const [selected, setSelected] = useState(null)

  const load = async () => {
    setLoading(true)
    try {
      const params = {}
      if (filters.q)      params.q      = filters.q
      if (filters.status) params.status = filters.status
      if (filters.type)   params.type   = filters.type
      const r = await adminAPI.getBookings(params)
      setBookings(r.data.results || r.data || [])
    } catch { toast.error('Failed to load bookings') }
    finally { setLoading(false) }
  }

  useEffect(() => { load() }, [])

  const updateStatus = async (bookingId, newStatus) => {
    try {
      await adminAPI.updateBooking(bookingId, { status: newStatus })
      toast.success(`Booking ${newStatus.toLowerCase()}`)
      load()
      setSelected(null)
    } catch { toast.error('Update failed') }
  }

  return (
    <div>
      <div style={{ display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:'1.25rem', flexWrap:'wrap', gap:'0.75rem' }}>
        <h2 style={{ color:'#e2e8f0', margin:0 }}>📋 Bookings</h2>
        <div style={{ display:'flex', gap:'0.5rem', flexWrap:'wrap' }}>
          <div className="admin-search">
            <FiSearch size={14} style={{ color:'#64748b' }} />
            <input placeholder="Booking ID / user..." value={filters.q}
              onChange={e => setFilters(p => ({ ...p, q: e.target.value }))}
              onKeyDown={e => e.key === 'Enter' && load()} />
          </div>
          <select className="admin-input" style={{ width:'auto' }} value={filters.status}
            onChange={e => setFilters(p => ({ ...p, status: e.target.value }))}>
            <option value="">All Status</option>
            {['CONFIRMED','PENDING','CANCELLED','COMPLETED'].map(s => <option key={s} value={s}>{s}</option>)}
          </select>
          <select className="admin-input" style={{ width:'auto' }} value={filters.type}
            onChange={e => setFilters(p => ({ ...p, type: e.target.value }))}>
            <option value="">All Types</option>
            {['FLIGHT','HOTEL','TRAIN','BUS','HOLIDAY'].map(t => <option key={t} value={t}>{t}</option>)}
          </select>
          <button className="ab ab-info" style={{ cursor:'pointer', border:'none', padding:'0.5rem 1rem' }} onClick={load}>
            <FiFilter size={12} /> Apply
          </button>
        </div>
      </div>

      <div className="admin-card">
        <div className="admin-table-wrap">
          <table className="admin-table">
            <thead><tr>
              <th>Booking ID</th><th>User</th><th>Type</th>
              <th>Amount</th><th>Status</th><th>Date</th><th>Actions</th>
            </tr></thead>
            <tbody>
              {loading
                ? <tr><td colSpan={7} style={{ textAlign:'center', padding:'2rem', color:'#64748b' }}>Loading...</td></tr>
                : bookings.length === 0
                ? <tr><td colSpan={7} style={{ textAlign:'center', padding:'2rem', color:'#64748b' }}>No bookings found</td></tr>
                : bookings.map(b => (
                  <tr key={b.booking_id}>
                    <td style={{ fontFamily:'monospace', fontSize:'0.75rem' }}>{b.booking_id}</td>
                    <td>{typeof b.user === 'object' ? b.user?.username : b.user}</td>
                    <td><span style={{ display:'flex', alignItems:'center', gap:4 }}>{TYPE_ICONS[b.booking_type]} {b.booking_type}</span></td>
                    <td style={{ fontWeight:600, color:'#10b981' }}>₹{Number(b.final_amount).toLocaleString('en-IN')}</td>
                    <td><span className={`ab ${STATUS_CLASS[b.status] || 'ab-gray'}`}>{b.status}</span></td>
                    <td>{new Date(b.created_at).toLocaleDateString('en-IN', { day:'numeric', month:'short', year:'numeric' })}</td>
                    <td>
                      <button className="ab ab-info" style={{ cursor:'pointer', border:'none' }}
                        onClick={() => setSelected(b)}>Manage</button>
                    </td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Status Modal */}
      {selected && (
        <div style={{ position:'fixed', inset:0, background:'rgba(0,0,0,0.6)', display:'flex', alignItems:'center', justifyContent:'center', zIndex:1000 }}>
          <div style={{ background:'#0d1424', border:'1px solid rgba(255,255,255,0.1)', borderRadius:12, padding:'1.5rem', width:360 }}>
            <h3 style={{ margin:'0 0 0.5rem', color:'#e2e8f0' }}>Manage Booking</h3>
            <p style={{ fontSize:'0.82rem', color:'#94a3b8', marginBottom:'1rem', fontFamily:'monospace' }}>{selected.booking_id}</p>
            <p style={{ fontSize:'0.85rem', color:'#94a3b8', marginBottom:'1rem' }}>
              Current: <span className={`ab ${STATUS_CLASS[selected.status]}`}>{selected.status}</span>
            </p>
            <p style={{ fontSize:'0.82rem', color:'#94a3b8', marginBottom:'0.75rem' }}>Change status to:</p>
            <div style={{ display:'flex', flexWrap:'wrap', gap:'0.5rem', marginBottom:'1rem' }}>
              {['CONFIRMED','PENDING','CANCELLED','COMPLETED'].map(s => (
                <button key={s} className={`ab ${STATUS_CLASS[s]}`}
                  style={{ cursor:'pointer', border:'none', padding:'0.5rem 1rem' }}
                  onClick={() => updateStatus(selected.booking_id, s)}>{s}</button>
              ))}
            </div>
            <button className="ab ab-gray" style={{ cursor:'pointer', border:'none', padding:'0.6rem 1.5rem', width:'100%' }}
              onClick={() => setSelected(null)}>Cancel</button>
          </div>
        </div>
      )}
    </div>
  )
}
