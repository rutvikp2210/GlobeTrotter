import { useState, useEffect } from 'react'
import { adminAPI } from '../../api/admin'
import { FiPlus, FiTrash2, FiEdit2 } from 'react-icons/fi'
import toast from 'react-hot-toast'

const EMPTY = { code:'', description:'', discount_type:'FIXED', discount_value:'', max_discount:'',
  min_booking_amount:'', usage_limit:1000, applicable_on:'ALL',
  valid_from: new Date().toISOString().slice(0,10),
  valid_to: new Date(Date.now()+365*86400000).toISOString().slice(0,10), is_active:true }

export default function AdminPromos() {
  const [promos, setPromos]   = useState([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [form, setForm]       = useState(EMPTY)
  const [editId, setEditId]   = useState(null)
  const [saving, setSaving]   = useState(false)

  const load = async () => {
    setLoading(true)
    try { const r = await adminAPI.getPromos(); setPromos(r.data.results || r.data || []) }
    catch { toast.error('Failed') }
    finally { setLoading(false) }
  }

  useEffect(() => { load() }, [])

  const handleSave = async (e) => {
    e.preventDefault()
    setSaving(true)
    try {
      const payload = { ...form, discount_value: parseFloat(form.discount_value), usage_limit: parseInt(form.usage_limit), min_booking_amount: parseFloat(form.min_booking_amount) || 0 }
      if (editId) await adminAPI.updatePromo(editId, payload)
      else        await adminAPI.createPromo(payload)
      toast.success(editId ? 'Promo updated' : 'Promo created')
      setShowForm(false); setForm(EMPTY); setEditId(null); load()
    } catch (err) {
      const d = err.response?.data
      toast.error(typeof d === 'object' ? Object.values(d)[0]?.[0] || 'Error' : 'Error')
    } finally { setSaving(false) }
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this promo code?')) return
    try { await adminAPI.deletePromo(id); toast.success('Deleted'); load() }
    catch { toast.error('Delete failed') }
  }

  const handleEdit = (p) => {
    setForm({ ...p, valid_from: p.valid_from?.slice(0,10), valid_to: p.valid_to?.slice(0,10), discount_value: String(p.discount_value), max_discount: String(p.max_discount || ''), min_booking_amount: String(p.min_booking_amount || '') })
    setEditId(p.id); setShowForm(true)
  }

  const f = (key) => ({ value: form[key] || '', onChange: e => setForm(p => ({ ...p, [key]: e.target.value })) })

  return (
    <div>
      <div style={{ display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:'1.25rem' }}>
        <h2 style={{ color:'#e2e8f0', margin:0 }}>🏷 Promo Codes</h2>
        <button className="ab ab-success" style={{ cursor:'pointer', border:'none', padding:'0.6rem 1.25rem' }}
          onClick={() => { setShowForm(true); setForm(EMPTY); setEditId(null) }}>
          <FiPlus size={13} /> New Promo
        </button>
      </div>

      <div className="admin-card">
        <div className="admin-table-wrap">
          <table className="admin-table">
            <thead><tr>
              <th>Code</th><th>Description</th><th>Discount</th>
              <th>Applicable On</th><th>Used / Limit</th><th>Valid Until</th><th>Status</th><th>Actions</th>
            </tr></thead>
            <tbody>
              {loading
                ? <tr><td colSpan={8} style={{ textAlign:'center', padding:'2rem', color:'#64748b' }}>Loading...</td></tr>
                : promos.map(p => (
                  <tr key={p.id}>
                    <td style={{ fontWeight:700, fontFamily:'monospace', color:'#818cf8' }}>{p.code}</td>
                    <td style={{ maxWidth:200, overflow:'hidden', textOverflow:'ellipsis', whiteSpace:'nowrap' }}>{p.description}</td>
                    <td>
                      {p.discount_type === 'PERCENT'
                        ? <span className="ab ab-info">{p.discount_value}% {p.max_discount ? `(max ₹${p.max_discount})` : ''}</span>
                        : <span className="ab ab-success">₹{p.discount_value} OFF</span>}
                    </td>
                    <td><span className="ab ab-gray">{p.applicable_on}</span></td>
                    <td>{p.used_count} / {p.usage_limit}</td>
                    <td>{p.valid_to ? new Date(p.valid_to).toLocaleDateString('en-IN') : '—'}</td>
                    <td><span className={`ab ${p.is_active ? 'ab-success' : 'ab-danger'}`}>{p.is_active ? 'Active' : 'Inactive'}</span></td>
                    <td>
                      <div style={{ display:'flex', gap:'0.3rem' }}>
                        <button className="ab ab-info" style={{ cursor:'pointer', border:'none' }} onClick={() => handleEdit(p)}><FiEdit2 size={11} /></button>
                        <button className="ab ab-danger" style={{ cursor:'pointer', border:'none' }} onClick={() => handleDelete(p.id)}><FiTrash2 size={11} /></button>
                      </div>
                    </td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Form Modal */}
      {showForm && (
        <div style={{ position:'fixed', inset:0, background:'rgba(0,0,0,0.7)', display:'flex', alignItems:'center', justifyContent:'center', zIndex:1000, padding:'1rem' }}>
          <div style={{ background:'#0d1424', border:'1px solid rgba(255,255,255,0.1)', borderRadius:12, padding:'1.5rem', width:'100%', maxWidth:500, maxHeight:'90vh', overflowY:'auto' }}>
            <h3 style={{ margin:'0 0 1.25rem', color:'#e2e8f0' }}>{editId ? 'Edit' : 'New'} Promo Code</h3>
            <form onSubmit={handleSave}>
              <div className="admin-form-grid">
                <div><label className="admin-label">Code *</label><input className="admin-input" required {...f('code')} style={{ textTransform:'uppercase' }} /></div>
                <div><label className="admin-label">Applicable On</label>
                  <select className="admin-input" value={form.applicable_on} onChange={e => setForm(p => ({ ...p, applicable_on: e.target.value }))}>
                    {['ALL','FLIGHT','HOTEL','TRAIN','BUS','HOLIDAY'].map(o => <option key={o}>{o}</option>)}
                  </select>
                </div>
                <div><label className="admin-label">Discount Type</label>
                  <select className="admin-input" value={form.discount_type} onChange={e => setForm(p => ({ ...p, discount_type: e.target.value }))}>
                    <option value="FLAT">Flat ₹</option><option value="PERCENT">Percent %</option>
                  </select>
                </div>
                <div><label className="admin-label">Discount Value *</label><input className="admin-input" type="number" required {...f('discount_value')} /></div>
                <div><label className="admin-label">Max Discount (₹)</label><input className="admin-input" type="number" {...f('max_discount')} /></div>
                <div><label className="admin-label">Min Booking (₹)</label><input className="admin-input" type="number" {...f('min_booking_amount')} /></div>
                <div><label className="admin-label">Usage Limit</label><input className="admin-input" type="number" {...f('usage_limit')} /></div>
                <div><label className="admin-label">Valid From</label><input className="admin-input" type="date" {...f('valid_from')} /></div>
                <div><label className="admin-label">Valid To</label><input className="admin-input" type="date" {...f('valid_to')} /></div>
                <div style={{ display:'flex', alignItems:'center', gap:'0.5rem', marginTop:'1.5rem' }}>
                  <input type="checkbox" id="is_active" checked={!!form.is_active}
                    onChange={e => setForm(p => ({ ...p, is_active: e.target.checked }))} />
                  <label htmlFor="is_active" className="admin-label" style={{ margin:0 }}>Active</label>
                </div>
              </div>
              <div style={{ gridColumn:'1/-1', marginTop:'0.75rem' }}>
                <label className="admin-label">Description</label>
                <input className="admin-input" {...f('description')} placeholder="e.g. 10% off on flights" />
              </div>
              <div style={{ display:'flex', gap:'0.5rem', marginTop:'1.25rem' }}>
                <button type="submit" className="ab ab-success" disabled={saving}
                  style={{ cursor:'pointer', border:'none', flex:1, padding:'0.7rem' }}>
                  {saving ? 'Saving...' : editId ? 'Update' : 'Create'}
                </button>
                <button type="button" className="ab ab-gray"
                  style={{ cursor:'pointer', border:'none', flex:1, padding:'0.7rem' }}
                  onClick={() => { setShowForm(false); setForm(EMPTY); setEditId(null) }}>Cancel</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
