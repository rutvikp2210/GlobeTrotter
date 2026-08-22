import { useState, useEffect } from 'react'
import { adminAPI } from '../../api/admin'
import { FiSearch, FiUser, FiDollarSign } from 'react-icons/fi'
import toast from 'react-hot-toast'

export default function AdminUsers() {
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [q, setQ] = useState('')
  const [selected, setSelected] = useState(null)
  const [walletAmt, setWalletAmt] = useState('')

  const load = async (query = '') => {
    setLoading(true)
    try { const r = await adminAPI.getUsers(query); setUsers(r.data.results || r.data || []) }
    catch { toast.error('Failed to load users') }
    finally { setLoading(false) }
  }

  useEffect(() => { load() }, [])

  const toggleActive = async (u) => {
    const newState = !u.is_active
    try {
      await adminAPI.updateUser(u.id, { is_active: newState })
      toast.success(`User ${u.username} ${newState ? 'activated' : 'deactivated'}`)
      // Update local state immediately — don't wait for re-fetch
      setUsers(prev => prev.map(x => x.id === u.id ? { ...x, is_active: newState } : x))
    } catch { toast.error('Update failed') }
  }

  const addWallet = async (u) => {
    if (!walletAmt || isNaN(walletAmt)) { toast.error('Enter valid amount'); return }
    try {
      await adminAPI.updateUser(u.id, { wallet_amount: parseFloat(walletAmt) })
      toast.success(`₹${walletAmt} added to ${u.username}'s wallet`)
      setWalletAmt(''); setSelected(null); load(q)
    } catch { toast.error('Failed') }
  }

  return (
    <div>
      <div style={{ display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:'1.25rem' }}>
        <h2 style={{ color:'#e2e8f0', margin:0 }}>👥 Users</h2>
        <div className="admin-search">
          <FiSearch size={14} style={{ color:'#64748b' }} />
          <input placeholder="Search username / email..."
            value={q} onChange={e => setQ(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && load(q)} />
          <button className="ab ab-info" onClick={() => load(q)} style={{ cursor:'pointer', border:'none' }}>Search</button>
        </div>
      </div>

      <div className="admin-card">
        <div className="admin-table-wrap">
          <table className="admin-table">
            <thead><tr>
              <th>#</th><th>User</th><th>Email</th><th>Phone</th>
              <th>Wallet</th><th>Verified</th><th>Actions</th>
            </tr></thead>
            <tbody>
              {loading
                ? <tr><td colSpan={7} style={{ textAlign:'center', padding:'2rem', color:'#64748b' }}>Loading...</td></tr>
                : users.map(u => (
                  <tr key={u.id}>
                    <td>{u.id}</td>
                    <td>
                      <div style={{ display:'flex', alignItems:'center', gap:'0.5rem' }}>
                        <div className="admin-avatar" style={{ width:28, height:28, fontSize:'0.75rem' }}>
                          {u.username?.[0]?.toUpperCase()}
                        </div>
                        <div>
                          <p style={{ margin:0, fontWeight:600, fontSize:'0.82rem' }}>{u.username}</p>
                          <p style={{ margin:0, fontSize:'0.72rem', color:'#64748b' }}>{u.first_name} {u.last_name}</p>
                        </div>
                      </div>
                    </td>
                    <td>{u.email}</td>
                    <td>{u.phone || '—'}</td>
                    <td style={{ color:'#10b981', fontWeight:600 }}>₹{Number(u.mmt_wallet_balance).toLocaleString('en-IN')}</td>
                    <td><span className={`ab ${u.is_verified ? 'ab-success' : 'ab-gray'}`}>{u.is_verified ? 'Yes' : 'No'}</span></td>
                    <td>
                      <div style={{ display:'flex', gap:'0.4rem' }}>
                        <button className={`ab ${u.is_active !== false ? 'ab-warning' : 'ab-success'}`}
                          style={{ cursor:'pointer', border:'none' }}
                          onClick={() => toggleActive(u)}>
                          {u.is_active !== false ? 'Deactivate' : 'Activate'}
                        </button>
                        <button className="ab ab-info" style={{ cursor:'pointer', border:'none' }}
                          onClick={() => setSelected(u)}>
                          <FiDollarSign size={11} /> Wallet
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Wallet Modal */}
      {selected && (
        <div style={{ position:'fixed', inset:0, background:'rgba(0,0,0,0.6)', display:'flex', alignItems:'center', justifyContent:'center', zIndex:1000 }}>
          <div style={{ background:'#0d1424', border:'1px solid rgba(255,255,255,0.1)', borderRadius:12, padding:'1.5rem', width:320 }}>
            <h3 style={{ margin:'0 0 1rem', color:'#e2e8f0' }}>Add Wallet Funds</h3>
            <p style={{ fontSize:'0.85rem', color:'#94a3b8', marginBottom:'1rem' }}>
              User: <strong style={{ color:'#e2e8f0' }}>{selected.username}</strong><br/>
              Current: <strong style={{ color:'#10b981' }}>₹{Number(selected.mmt_wallet_balance).toLocaleString('en-IN')}</strong>
            </p>
            <input className="admin-input" type="number" placeholder="Amount to add"
              value={walletAmt} onChange={e => setWalletAmt(e.target.value)} style={{ marginBottom:'1rem' }} />
            <div style={{ display:'flex', gap:'0.5rem' }}>
              <button className="ab ab-success" style={{ cursor:'pointer', border:'none', flex:1, padding:'0.6rem' }}
                onClick={() => addWallet(selected)}>Add Funds</button>
              <button className="ab ab-gray" style={{ cursor:'pointer', border:'none', flex:1, padding:'0.6rem' }}
                onClick={() => { setSelected(null); setWalletAmt('') }}>Cancel</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
