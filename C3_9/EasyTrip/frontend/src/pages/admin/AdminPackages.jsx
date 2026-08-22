import { useState, useEffect } from 'react'
import { adminAPI } from '../../api/admin'
import { FiSearch, FiToggleLeft, FiToggleRight, FiTrash2 } from 'react-icons/fi'
import toast from 'react-hot-toast'

export default function AdminPackages() {
  const [packages, setPackages] = useState([])
  const [loading, setLoading]   = useState(true)
  const [q, setQ]               = useState('')
  const [retraining, setRetraining] = useState(false)

  const load = async (query = '') => {
    setLoading(true)
    try { const r = await adminAPI.getPackages(query); setPackages(r.data.results || r.data || []) }
    catch { toast.error('Failed to load packages') }
    finally { setLoading(false) }
  }

  useEffect(() => { load() }, [])

  const toggleFeatured = async (pkg) => {
    const newState = !pkg.is_featured
    try {
      await adminAPI.updatePackage(pkg.id, { is_featured: newState })
      toast.success(`Package ${newState ? 'featured' : 'unfeatured'}`)
      setPackages(prev => prev.map(p => p.id === pkg.id ? { ...p, is_featured: newState } : p))
    } catch { toast.error('Update failed') }
  }

  const toggleActive = async (pkg) => {
    const newState = !pkg.is_active
    try {
      await adminAPI.updatePackage(pkg.id, { is_active: newState })
      toast.success(`Package ${newState ? 'activated' : 'deactivated'}`)
      setPackages(prev => prev.map(p => p.id === pkg.id ? { ...p, is_active: newState } : p))
    } catch { toast.error('Update failed') }
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this package?')) return
    try { await adminAPI.deletePackage(id); toast.success('Deleted'); load(q) }
    catch { toast.error('Delete failed') }
  }

  const retrain = async () => {
    setRetraining(true)
    try {
      const r = await adminAPI.retrainModels()
      toast.success(`ML models retrained: ${r.data.price_model}`)
    } catch { toast.error('Retrain failed') }
    finally { setRetraining(false) }
  }

  return (
    <div>
      <div style={{ display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:'1.25rem', flexWrap:'wrap', gap:'0.75rem' }}>
        <h2 style={{ color:'#e2e8f0', margin:0 }}>🏖 Holiday Packages</h2>
        <div style={{ display:'flex', gap:'0.5rem' }}>
          <div className="admin-search">
            <FiSearch size={14} style={{ color:'#64748b' }} />
            <input placeholder="Search title / destination..." value={q}
              onChange={e => setQ(e.target.value)} onKeyDown={e => e.key === 'Enter' && load(q)} />
            <button className="ab ab-info" style={{ cursor:'pointer', border:'none' }} onClick={() => load(q)}>Search</button>
          </div>
          <button className="ab ab-warning" style={{ cursor:'pointer', border:'none', padding:'0.5rem 1rem' }}
            onClick={retrain} disabled={retraining}>
            🤖 {retraining ? 'Retraining...' : 'Retrain ML'}
          </button>
        </div>
      </div>

      <div className="admin-card">
        <div className="admin-table-wrap">
          <table className="admin-table">
            <thead><tr>
              <th>Title</th><th>Destination</th><th>Category</th>
              <th>Price</th><th>Duration</th><th>Rating</th>
              <th>Active</th><th>Featured</th><th>Actions</th>
            </tr></thead>
            <tbody>
              {loading
                ? <tr><td colSpan={9} style={{ textAlign:'center', padding:'2rem', color:'#64748b' }}>Loading...</td></tr>
                : packages.map(pkg => (
                  <tr key={pkg.id}>
                    <td style={{ fontWeight:600, maxWidth:200, overflow:'hidden', textOverflow:'ellipsis', whiteSpace:'nowrap' }}>
                      {pkg.title}
                    </td>
                    <td>{pkg.destination}</td>
                    <td><span className="ab ab-info">{pkg.category_name || '—'}</span></td>
                    <td style={{ color:'#10b981', fontWeight:600 }}>₹{Number(pkg.price_per_person).toLocaleString('en-IN')}</td>
                    <td>{pkg.duration_days}D/{pkg.duration_nights}N</td>
                    <td style={{ color:'#f59e0b' }}>⭐ {pkg.avg_rating}</td>
                    <td>
                      <button onClick={() => toggleActive(pkg)} style={{ background:'none', border:'none', cursor:'pointer', fontSize:'1.2rem', color: pkg.is_active ? '#10b981' : '#ef4444' }}>
                        {pkg.is_active ? <FiToggleRight /> : <FiToggleLeft />}
                      </button>
                    </td>
                    <td>
                      <button onClick={() => toggleFeatured(pkg)} style={{ background:'none', border:'none', cursor:'pointer', fontSize:'1.2rem', color: pkg.is_featured ? '#f59e0b' : '#64748b' }}>
                        {pkg.is_featured ? '⭐' : '☆'}
                      </button>
                    </td>
                    <td>
                      <button className="ab ab-danger" style={{ cursor:'pointer', border:'none' }} onClick={() => handleDelete(pkg.id)}>
                        <FiTrash2 size={11} />
                      </button>
                    </td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
