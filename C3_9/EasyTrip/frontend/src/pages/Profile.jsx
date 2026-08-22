import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { authAPI, itineraryAPI } from '../api'
import toast from 'react-hot-toast'
import {
  FiUser, FiMail, FiPhone, FiEdit3, FiSave, FiX,
  FiCreditCard, FiMapPin, FiCalendar, FiEye,
} from 'react-icons/fi'
import './Profile.css'

export default function Profile() {
  const { user, refreshProfile } = useAuth()
  const [editing, setEditing] = useState(false)
  const [form, setForm] = useState({ first_name: '', last_name: '', email: '', phone: '' })
  const [wallet, setWallet] = useState(null)
  const [addAmount, setAddAmount] = useState('')
  const [saving, setSaving] = useState(false)
  const [addingFunds, setAddingFunds] = useState(false)
  const [itineraries, setItineraries] = useState([])
  const [itiLoading, setItiLoading] = useState(true)

  useEffect(() => {
    if (user) {
      setForm({
        first_name: user.first_name || '',
        last_name: user.last_name || '',
        email: user.email || '',
        phone: user.phone || '',
      })
    }
    authAPI.getWallet().then(r => setWallet(r.data)).catch(() => {})
    itineraryAPI
      .listTrips()
      .then(r => setItineraries(r.data))
      .catch(() => {})
      .finally(() => setItiLoading(false))
  }, [user])

  const handleSave = async () => {
    setSaving(true)
    try {
      await authAPI.updateProfile(form)
      await refreshProfile()
      setEditing(false)
      toast.success('Profile updated!')
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Update failed')
    } finally {
      setSaving(false)
    }
  }

  const handleAddFunds = async () => {
    if (!addAmount || parseFloat(addAmount) <= 0) {
      toast.error('Enter a valid amount')
      return
    }
    setAddingFunds(true)
    try {
      const res = await authAPI.addWalletFunds(addAmount)
      setWallet(res.data)
      setAddAmount('')
      toast.success('Added to wallet!')
    } catch {
      toast.error('Failed to add funds')
    } finally {
      setAddingFunds(false)
    }
  }

  return (
    <div className="profile-page">
      <div className="profile-hero">
        <div className="profile-hero-bg" />
        <div className="container profile-hero-content">
          <div className="profile-avatar">
            {user?.username?.[0]?.toUpperCase() || 'U'}
          </div>
          <div>
            <h1>{user?.first_name} {user?.last_name}</h1>
            <p>@{user?.username}</p>
            {user?.email && <p className="profile-email">{user.email}</p>}
          </div>
        </div>
      </div>

      <div className="container profile-layout">
        <div className="profile-card card">
          <div className="profile-card-header">
            <h2><FiUser /> Personal Information</h2>
            {!editing ? (
              <button className="btn btn-outline btn-sm" onClick={() => setEditing(true)}>
                <FiEdit3 /> Edit
              </button>
            ) : (
              <div style={{ display: 'flex', gap: '0.5rem' }}>
                <button className="btn btn-primary btn-sm" onClick={handleSave} disabled={saving}>
                  <FiSave /> {saving ? 'Saving...' : 'Save'}
                </button>
                <button className="btn btn-outline btn-sm" onClick={() => setEditing(false)}>
                  <FiX /> Cancel
                </button>
              </div>
            )}
          </div>

          <div className="profile-fields">
            {[
              { label: 'First Name', key: 'first_name', icon: <FiUser />, placeholder: 'John' },
              { label: 'Last Name',  key: 'last_name',  icon: <FiUser />, placeholder: 'Doe' },
              { label: 'Email',      key: 'email',      icon: <FiMail />, type: 'email', placeholder: 'john@example.com' },
              { label: 'Phone',      key: 'phone',      icon: <FiPhone />, placeholder: '+91 98765 43210' },
            ].map(field => (
              <div key={field.key} className="profile-field">
                <label className="form-label">{field.icon} {field.label}</label>
                {editing ? (
                  <input
                    className="form-input"
                    type={field.type || 'text'}
                    placeholder={field.placeholder}
                    value={form[field.key]}
                    onChange={e => setForm(p => ({ ...p, [field.key]: e.target.value }))}
                  />
                ) : (
                  <p className="profile-value">
                    {form[field.key] || <span className="profile-empty">Not set</span>}
                  </p>
                )}
              </div>
            ))}
          </div>

          <div className="profile-meta">
            <div className="meta-item">
              <span className="meta-label">Member Since</span>
              <span className="meta-value">
                {user?.date_joined
                  ? new Date(user.date_joined).toLocaleDateString('en-IN', { year: 'numeric', month: 'long' })
                  : 'N/A'}
              </span>
            </div>
            <div className="meta-item">
              <span className="meta-label">Account Type</span>
              <span className="meta-value">{user?.is_staff ? 'Admin' : 'User'}</span>
            </div>
          </div>
        </div>

        <div className="wallet-card card">
          <h2><FiCreditCard /> My Wallet</h2>
          <div className="wallet-balance">
            <p className="wallet-label">Available Balance</p>
            <p className="wallet-amount">
              {wallet ? Number(wallet.balance).toLocaleString('en-IN') : 'Loading...'}
            </p>
          </div>
          <div className="add-funds-form">
            <label className="form-label">Add Money to Wallet</label>
            <div className="add-funds-row">
              <div className="input-icon-wrap" style={{ flex: 1 }}>
                <span style={{ position: 'absolute', left: '0.875rem', color: 'var(--text-muted)', fontWeight: 600, zIndex: 1 }}>
                  Rs
                </span>
                <input
                  type="number"
                  className="form-input"
                  placeholder="Amount"
                  value={addAmount}
                  onChange={e => setAddAmount(e.target.value)}
                  min="1"
                  style={{ paddingLeft: '2.5rem' }}
                />
              </div>
              <button className="btn btn-primary" onClick={handleAddFunds} disabled={addingFunds}>
                {addingFunds ? 'Adding...' : 'Add'}
              </button>
            </div>
            <div className="quick-amounts">
              {[500, 1000, 2000, 5000].map(amt => (
                <button key={amt} className="quick-amt-btn" onClick={() => setAddAmount(amt.toString())}>
                  +{amt.toLocaleString('en-IN')}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      <div className="container profile-itineraries">
        <div className="profile-iti-header">
          <h2><FiMapPin /> My Itineraries</h2>
          <Link to="/itinerary" className="btn btn-outline btn-sm">
            <FiMapPin /> Plan New Trip
          </Link>
        </div>

        {itiLoading ? (
          <p className="profile-iti-loading">Loading itineraries...</p>
        ) : itineraries.length === 0 ? (
          <div className="profile-iti-empty card">
            <p>No trips planned yet.</p>
            <Link to="/itinerary" className="btn btn-primary btn-sm">Start Planning</Link>
          </div>
        ) : (
          <div className="profile-iti-grid">
            {itineraries.map(trip => (
              <div key={trip.id} className="profile-iti-card card">
                <div className="profile-iti-name">{trip.name}</div>
                <div className="profile-iti-dates">
                  <FiCalendar /> {trip.start_date} to {trip.end_date}
                </div>
                <div className="profile-iti-meta">
                  <span><FiMapPin /> {trip.stop_count ?? 0} stops</span>
                  {trip.is_public && <span className="profile-iti-public">Public</span>}
                </div>
                <Link
                  to={"/itinerary/" + trip.id}
                  className="btn btn-outline btn-sm profile-iti-view"
                >
                  <FiEye /> View Trip
                </Link>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
