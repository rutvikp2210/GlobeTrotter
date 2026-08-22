import { useState, useEffect } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { holidaysAPI, bookingsAPI, mlAPI } from '../api'
import { useAuth } from '../context/AuthContext'
import toast from 'react-hot-toast'
import { BsSun } from 'react-icons/bs'
import { FiMapPin, FiCalendar, FiUsers, FiCheck, FiArrowLeft } from 'react-icons/fi'
import WeatherDemandWidget from '../components/WeatherDemandWidget'

export default function HolidayDetail() {
  const { id }       = useParams()
  const navigate     = useNavigate()
  const { isAuthenticated, user } = useAuth()

  const [pkg, setPkg]             = useState(null)
  const [loading, setLoading]     = useState(true)
  const [booking, setBooking]     = useState(false)
  const [numAdults, setNumAdults] = useState(2)
  const [numChildren, setNumChildren] = useState(0)
  const [departureId, setDepartureId] = useState('')
  const [similar, setSimilar]     = useState([])
  const [prediction, setPrediction] = useState(null)

  useEffect(() => {
    setLoading(true)
    holidaysAPI.getPackageDetail(id)
      .then(r => {
        setPkg(r.data)
        const first = (r.data.departures || []).find(d => d.available_slots > 0)
        if (first) setDepartureId(first.id)
        mlAPI.getSimilarPackages(id).then(s => setSimilar((s.data.results || s.data || []).slice(0,3))).catch(() => {})
        mlAPI.getPricePrediction(id).then(p => setPrediction(p.data)).catch(() => {})
      })
      .catch(() => toast.error('Failed to load package'))
      .finally(() => setLoading(false))
  }, [id])

  const handleBook = async () => {
    if (!isAuthenticated) { toast.error('Please log in'); navigate('/login'); return }
    if (!departureId)     { toast.error('Please select a departure date'); return }
    const total = parseInt(numAdults) + parseInt(numChildren || 0)
    setBooking(true)
    try {
      const name = user ? (`${user.first_name||''} ${user.last_name||''}`.trim() || user.username) : 'Traveler 1'
      const travelers = Array.from({ length: total }, (_, i) => ({ name: i === 0 ? name : `Traveler ${i+1}`, age: 30 }))
      const res = await bookingsAPI.createHoliday({
        package_id: pkg.id, departure_id: departureId,
        num_adults: parseInt(numAdults), num_children: parseInt(numChildren || 0), travelers,
      })
      // No success toast — confirmation shown after payment
      navigate(`/bookings/${res.data.booking_id || res.data.id}`)
    } catch (err) {
      toast.error(err.response?.data?.error || 'Booking failed')
    } finally { setBooking(false) }
  }

  if (loading) return (
    <div className="loading-container">
      <div className="spinner" /><p>Loading package...</p>
    </div>
  )

  if (!pkg) return (
    <div className="empty-state">
      <p>Package not found.</p>
      <button className="btn btn-primary" onClick={() => navigate('/holidays')} style={{ marginTop: '1rem' }}>
        ← Back to Holidays
      </button>
    </div>
  )

  const persons    = parseInt(numAdults) + parseInt(numChildren || 0)
  const totalPrice = Number(pkg.price_per_person) * persons

  const toArray = (val) => {
    if (!val) return []
    if (Array.isArray(val)) return val
    if (typeof val === 'string') return val.split('\n').map(s => s.trim()).filter(Boolean)
    return []
  }
  const highlights = toArray(pkg.highlights)
  const inclusions = toArray(pkg.inclusions)
  const exclusions = toArray(pkg.exclusions)

  return (
    <div style={{ minHeight: '100vh', background: 'var(--bg-primary)' }}>

      {/* Hero */}
      <div style={{ background: 'linear-gradient(135deg,#0f172a,#1c1209)', padding: '3rem 0 2rem', borderBottom: '1px solid var(--border)' }}>
        <div className="container">
          <button className="btn btn-ghost" onClick={() => navigate('/holidays')} style={{ marginBottom: '1rem' }}>
            <FiArrowLeft /> Back to Packages
          </button>
          <div className="badge badge-warning" style={{ marginBottom: '0.75rem' }}>
            <BsSun /> {pkg.category?.name || 'Holiday'}
          </div>
          <h1 style={{ fontSize: 'clamp(1.5rem,4vw,2.5rem)', marginBottom: '0.5rem' }}>{pkg.title}</h1>
          <p style={{ color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <FiMapPin /> {pkg.destination}
          </p>
          <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap', marginTop: '0.75rem' }}>
            <span className="chip"><FiCalendar size={12} /> {pkg.duration_days} Days / {pkg.duration_nights} Nights</span>
            <span className="chip"><FiUsers size={12} /> Max {pkg.max_persons} Persons</span>
            {pkg.includes_meals   && <span className="chip">🍽 Meals</span>}
            {pkg.includes_hotel   && <span className="chip">🏨 Hotel</span>}
            {pkg.includes_flight  && <span className="chip">✈ Flights</span>}
          </div>
        </div>
      </div>

      {/* Body */}
      <div className="container" style={{ display: 'grid', gridTemplateColumns: '1fr 300px', gap: '1.5rem', padding: '1.5rem', alignItems: 'start' }}>

        {/* Left column */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>

          {/* About */}
          <div className="card">
            <h2 style={{ marginBottom: '1rem' }}>About This Package</h2>
            <p style={{ color: 'var(--text-secondary)', lineHeight: 1.8 }}>{pkg.description}</p>
          </div>

          {/* Highlights */}
          {highlights.length > 0 && (
            <div className="card">
              <h2 style={{ marginBottom: '1rem' }}>Highlights</h2>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                {highlights.map((h, i) => (
                  <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
                    <FiCheck style={{ color: 'var(--success)', flexShrink: 0 }} /> {h}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Inclusions */}
          {inclusions.length > 0 && (
            <div className="card">
              <h2 style={{ marginBottom: '1rem' }}>Inclusions</h2>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2,1fr)', gap: '0.5rem' }}>
                {inclusions.map((inc, i) => (
                  <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                    <FiCheck style={{ color: 'var(--success)' }} /> {inc}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Exclusions */}
          {exclusions.length > 0 && (
            <div className="card">
              <h2 style={{ marginBottom: '1rem' }}>Exclusions</h2>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                {exclusions.map((ex, i) => (
                  <p key={i} style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>✗ {ex}</p>
                ))}
              </div>
            </div>
          )}

          {/* Weather & Demand Widget */}
          <WeatherDemandWidget packageId={pkg.id} destination={pkg.destination} />

          {/* AI Price Insight */}
          {prediction && (
            <div className="card" style={{ border: '1px solid rgba(99,102,241,0.3)' }}>
              <h2 style={{ marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                🤖 AI Price Insight
                {prediction.ai_powered && (
                  <span style={{ fontSize: '0.7rem', background: 'rgba(99,102,241,0.15)', color: '#818cf8', padding: '2px 8px', borderRadius: 20, fontWeight: 500 }}>
                    Gemini
                  </span>
                )}
              </h2>
              <div style={{ display: 'flex', gap: '1.5rem', flexWrap: 'wrap', marginBottom: '0.75rem' }}>
                <div>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Current Price</p>
                  <p style={{ fontWeight: 700 }}>₹{Number(prediction.actual_price).toLocaleString('en-IN')}</p>
                </div>
                <div>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Predicted Price</p>
                  <p style={{ fontWeight: 700, color: prediction.price_trend === 'higher' ? '#ef4444' : '#10b981' }}>
                    ₹{Number(prediction.predicted_price).toLocaleString('en-IN')} {prediction.price_trend === 'higher' ? '↑' : '↓'}
                  </p>
                </div>
                <div>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Demand</p>
                  <p style={{ fontWeight: 700 }}>{prediction.demand_label}</p>
                </div>
                {prediction.best_month && (
                  <div>
                    <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Best Month</p>
                    <p style={{ fontWeight: 700, color: '#10b981' }}>📅 {prediction.best_month}</p>
                  </div>
                )}
              </div>
              {prediction.reasoning && (
                <div style={{ background: 'rgba(99,102,241,0.08)', border: '1px solid rgba(99,102,241,0.2)', borderRadius: 8, padding: '0.75rem', fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                  💡 {prediction.reasoning}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Booking Panel */}
        <div className="glass" style={{ borderRadius: 'var(--radius-lg)', padding: '1.5rem', position: 'sticky', top: 90, display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <h3>Book This Package</h3>

          <div className="form-group">
            <label className="form-label">Departure Date</label>
            <select className="form-input" value={departureId} onChange={e => setDepartureId(e.target.value)}>
              <option value="">Select departure</option>
              {(pkg.departures || []).map(d => (
                <option key={d.id} value={d.id} disabled={d.available_slots <= 0}>
                  {new Date(d.departure_date).toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'})}
                  {' → '}
                  {new Date(d.return_date).toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'})}
                  {' '}({d.available_slots} slots)
                </option>
              ))}
            </select>
            {!(pkg.departures?.length) && <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>No departures scheduled.</p>}
          </div>

          <div className="form-group">
            <label className="form-label">Adults</label>
            <input type="number" min={pkg.min_persons||1} max={pkg.max_persons} className="form-input"
              value={numAdults} onChange={e => setNumAdults(e.target.value)} />
          </div>

          <div className="form-group">
            <label className="form-label">Children</label>
            <input type="number" min="0" className="form-input"
              value={numChildren} onChange={e => setNumChildren(e.target.value)} />
          </div>

          <div style={{ background: 'rgba(99,102,241,0.08)', border: '1px solid rgba(99,102,241,0.2)', borderRadius: 'var(--radius-md)', padding: '1rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.875rem', color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
              <span>₹{Number(pkg.price_per_person).toLocaleString('en-IN')} × {persons} person{persons>1?'s':''}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 700 }}>
              <span>Total</span>
              <span className="price-highlight" style={{ fontSize: '1.25rem' }}>₹{totalPrice.toLocaleString('en-IN')}</span>
            </div>
          </div>

          <button className="btn btn-primary w-full" onClick={handleBook} disabled={booking}>
            {booking ? 'Booking...' : `Book Now — ₹${totalPrice.toLocaleString('en-IN')}`}
          </button>

          {!isAuthenticated && (
            <p style={{ textAlign: 'center', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
              <Link to="/login" style={{ color: 'var(--primary-light)' }}>Log in</Link> to book
            </p>
          )}
        </div>
      </div>

      {/* Similar Packages */}
      {similar.length > 0 && (
        <div className="container" style={{ padding: '0 1.5rem 3rem' }}>
          <h2 style={{ marginBottom: '1rem' }}>🔍 Similar Packages</h2>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill,minmax(260px,1fr))', gap: '1rem' }}>
            {similar.map(sp => (
              <Link key={sp.id} to={`/holidays/${sp.id}`} className="card" style={{ padding: '1rem', textDecoration: 'none' }}>
                <div className="badge badge-primary" style={{ marginBottom: '0.5rem' }}>{sp.category_name || 'Package'}</div>
                <h3 style={{ fontSize: '0.95rem', marginBottom: '0.25rem' }}>{sp.title}</h3>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
                  <FiMapPin size={11} /> {sp.destination} · {sp.duration_days} Days
                </p>
                <p className="price-highlight" style={{ fontWeight: 700 }}>
                  ₹{Number(sp.price_per_person).toLocaleString('en-IN')}/person
                </p>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
