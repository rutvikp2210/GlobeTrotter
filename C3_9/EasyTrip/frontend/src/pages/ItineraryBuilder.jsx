import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { itineraryAPI } from '../api'
import toast from 'react-hot-toast'
import {
  FiMapPin, FiCalendar, FiPlus, FiTrash2, FiChevronDown,
  FiChevronUp, FiSave, FiEye, FiGlobe, FiLock,
  FiClock, FiDollarSign, FiActivity,
} from 'react-icons/fi'
import { MdFlight } from 'react-icons/md'
import './ItineraryBuilder.css'

const ACTIVITY_TYPES = [
  { value: 'SIGHTSEEING', label: '🏛 Sightseeing' },
  { value: 'FOOD',        label: '🍽 Food & Drink' },
  { value: 'ADVENTURE',   label: '🧗 Adventure' },
  { value: 'RELAXATION',  label: '🛁 Relaxation' },
  { value: 'OTHER',       label: '📌 Other' },
]

// ─── helpers ────────────────────────────────────────────────────────────────
const emptyStop = () => ({
  _key: Date.now() + Math.random(),
  city: '', country: '', arrival_date: '', departure_date: '',
  order: 0,
  activities: [],
})

const emptyActivity = (stopDate) => ({
  _key: Date.now() + Math.random(),
  name: '', activity_type: 'SIGHTSEEING',
  date: stopDate || '',
  start_time: '',
  duration_hours: '1.0',
  estimated_cost: '0',
  description: '',
})

export default function ItineraryBuilder() {
  const navigate = useNavigate()

  // ── trip list ──────────────────────────────────────────────────────────────
  const [trips, setTrips]   = useState([])
  const [loading, setLoading] = useState(true)

  // ── form state ─────────────────────────────────────────────────────────────
  const [showForm, setShowForm] = useState(false)
  const [saving, setSaving]     = useState(false)

  const [tripName, setTripName]         = useState('')
  const [startDate, setStartDate]       = useState('')
  const [endDate, setEndDate]           = useState('')
  const [description, setDescription]   = useState('')
  const [isPublic, setIsPublic]         = useState(false)
  const [stops, setStops]               = useState([emptyStop()])
  const [openStops, setOpenStops]       = useState({})          // stop index → bool

  // ── load existing trips ────────────────────────────────────────────────────
  useEffect(() => {
    itineraryAPI.listTrips()
      .then(r => setTrips(r.data))
      .catch(() => toast.error('Could not load trips'))
      .finally(() => setLoading(false))
  }, [])

  // ── stop helpers ───────────────────────────────────────────────────────────
  const addStop = () => {
    const s = emptyStop()
    s.arrival_date = startDate || ''
    s.departure_date = startDate || ''
    setStops(prev => [...prev, s])
  }

  const updateStop = (idx, field, value) => {
    setStops(prev => prev.map((s, i) => i === idx ? { ...s, [field]: value } : s))
  }

  const removeStop = (idx) => {
    setStops(prev => prev.filter((_, i) => i !== idx))
  }

  const toggleStop = (idx) => {
    setOpenStops(prev => ({ ...prev, [idx]: !prev[idx] }))
  }

  // ── activity helpers ───────────────────────────────────────────────────────
  const addActivity = (stopIdx) => {
    const act = emptyActivity(stops[stopIdx].arrival_date)
    setStops(prev => prev.map((s, i) =>
      i === stopIdx ? { ...s, activities: [...s.activities, act] } : s
    ))
  }

  const updateActivity = (stopIdx, actIdx, field, value) => {
    setStops(prev => prev.map((s, i) =>
      i !== stopIdx ? s : {
        ...s,
        activities: s.activities.map((a, j) =>
          j !== actIdx ? a : { ...a, [field]: value }
        ),
      }
    ))
  }

  const removeActivity = (stopIdx, actIdx) => {
    setStops(prev => prev.map((s, i) =>
      i !== stopIdx ? s : { ...s, activities: s.activities.filter((_, j) => j !== actIdx) }
    ))
  }

  // ── budget summary ─────────────────────────────────────────────────────────
  const totalActivityCost = stops.reduce((sum, s) =>
    sum + s.activities.reduce((a, act) => a + (parseFloat(act.estimated_cost) || 0), 0), 0
  )

  // ── submit ─────────────────────────────────────────────────────────────────
  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!tripName || !startDate || !endDate) {
      toast.error('Trip name, start date, and end date are required')
      return
    }
    if (new Date(endDate) < new Date(startDate)) {
      toast.error('End date must be after start date')
      return
    }

    // validate stops
    for (let i = 0; i < stops.length; i++) {
      const s = stops[i]
      if (!s.city || !s.arrival_date || !s.departure_date) {
        toast.error(`Stop ${i + 1}: city, arrival date, and departure date are required`)
        return
      }
    }

    setSaving(true)
    try {
      // 1. create trip
      const tripRes = await itineraryAPI.createTrip({
        name: tripName,
        start_date: startDate,
        end_date: endDate,
        description,
        is_public: isPublic,
      })
      const tripId = tripRes.data.id

      // 2. create stops & their activities sequentially
      for (let i = 0; i < stops.length; i++) {
        const s = stops[i]
        const stopRes = await itineraryAPI.addStop(tripId, {
          city: s.city,
          country: s.country || '',
          arrival_date: s.arrival_date,
          departure_date: s.departure_date,
          order: i,
        })
        const stopId = stopRes.data.id

        for (const act of s.activities) {
          if (!act.name || !act.date) continue
          await itineraryAPI.addActivity(tripId, stopId, {
            name: act.name,
            activity_type: act.activity_type,
            date: act.date,
            start_time: act.start_time || null,
            duration_hours: parseFloat(act.duration_hours) || 1.0,
            estimated_cost: parseFloat(act.estimated_cost) || 0,
            description: act.description || '',
          })
        }
      }

      toast.success('Itinerary saved!')
      // refresh list
      const listRes = await itineraryAPI.listTrips()
      setTrips(listRes.data)
      // reset form
      resetForm()
    } catch (err) {
      const msg = err.response?.data
        ? Object.values(err.response.data).flat().join(' ')
        : 'Failed to save itinerary'
      toast.error(msg)
    } finally {
      setSaving(false)
    }
  }

  const resetForm = () => {
    setShowForm(false)
    setTripName('')
    setStartDate('')
    setEndDate('')
    setDescription('')
    setIsPublic(false)
    setStops([emptyStop()])
    setOpenStops({})
  }

  // ── delete trip ────────────────────────────────────────────────────────────
  const handleDelete = async (id) => {
    if (!window.confirm('Delete this trip?')) return
    try {
      await itineraryAPI.deleteTrip(id)
      setTrips(prev => prev.filter(t => t.id !== id))
      toast.success('Trip deleted')
    } catch {
      toast.error('Delete failed')
    }
  }

  // ── trip duration helper ───────────────────────────────────────────────────
  const tripDays = (s, e) => {
    const diff = (new Date(e) - new Date(s)) / 86400000
    return diff >= 0 ? Math.round(diff) + 1 : 0
  }

  return (
    <div className="ib-page">
      {/* ── header ─────────────────────────────────────────────────────── */}
      <div className="ib-hero">
        <div className="ib-hero-bg" />
        <div className="container ib-hero-content">
          <div>
            <h1 className="ib-hero-title">
              <FiMapPin /> My Itineraries
            </h1>
            <p className="ib-hero-sub">
              Plan your trip day by day — add destinations, activities, and track your budget.
            </p>
          </div>
          {!showForm && (
            <button className="btn btn-primary ib-new-btn" onClick={() => setShowForm(true)}>
              <FiPlus /> New Itinerary
            </button>
          )}
        </div>
      </div>

      <div className="container ib-body">

        {/* ── Create Form ─────────────────────────────────────────────────── */}
        {showForm && (
          <form className="ib-form card" onSubmit={handleSubmit}>
            <div className="ib-form-header">
              <h2><FiCalendar /> Plan a New Trip</h2>
              <button type="button" className="btn btn-ghost btn-sm" onClick={resetForm}>
                Cancel
              </button>
            </div>

            {/* trip basics */}
            <div className="ib-section">
              <h3 className="ib-section-title">Trip Details</h3>
              <div className="ib-grid-2">
                <div className="form-group">
                  <label className="form-label">Trip Name *</label>
                  <input
                    className="form-input"
                    placeholder="e.g. Europe Summer 2026"
                    value={tripName}
                    onChange={e => setTripName(e.target.value)}
                    required
                  />
                </div>
                <div className="form-group" />
                <div className="form-group">
                  <label className="form-label"><FiCalendar /> Start Date *</label>
                  <input
                    type="date"
                    className="form-input"
                    value={startDate}
                    onChange={e => setStartDate(e.target.value)}
                    required
                  />
                </div>
                <div className="form-group">
                  <label className="form-label"><FiCalendar /> End Date *</label>
                  <input
                    type="date"
                    className="form-input"
                    value={endDate}
                    min={startDate}
                    onChange={e => setEndDate(e.target.value)}
                    required
                  />
                </div>
                <div className="form-group ib-span-2">
                  <label className="form-label">Description</label>
                  <textarea
                    className="form-input ib-textarea"
                    placeholder="A brief note about your trip..."
                    value={description}
                    onChange={e => setDescription(e.target.value)}
                    rows={2}
                  />
                </div>
                <div className="form-group ib-visibility-row">
                  <label className="ib-toggle">
                    <input
                      type="checkbox"
                      checked={isPublic}
                      onChange={e => setIsPublic(e.target.checked)}
                    />
                    <span className="ib-toggle-slider" />
                  </label>
                  <span className="ib-toggle-label">
                    {isPublic ? <><FiGlobe /> Public trip</> : <><FiLock /> Private trip</>}
                  </span>
                </div>
              </div>
            </div>

            {/* stops */}
            <div className="ib-section">
              <div className="ib-section-header">
                <h3 className="ib-section-title">Destinations &amp; Activities</h3>
                <button type="button" className="btn btn-outline btn-sm" onClick={addStop}>
                  <FiPlus /> Add Stop
                </button>
              </div>

              {stops.length === 0 && (
                <p className="ib-empty-msg">No stops yet. Click "Add Stop" to begin.</p>
              )}

              {stops.map((stop, si) => (
                <div key={stop._key} className="ib-stop-card">
                  {/* stop header */}
                  <div className="ib-stop-header" onClick={() => toggleStop(si)}>
                    <div className="ib-stop-dot">{si + 1}</div>
                    <div className="ib-stop-preview">
                      <span className="ib-stop-city">{stop.city || `Stop ${si + 1}`}</span>
                      {stop.country && <span className="ib-stop-country">{stop.country}</span>}
                      {stop.arrival_date && (
                        <span className="ib-stop-dates">
                          {stop.arrival_date} → {stop.departure_date || '?'}
                        </span>
                      )}
                    </div>
                    <div className="ib-stop-actions">
                      <span className="ib-act-count">{stop.activities.length} activities</span>
                      <button
                        type="button"
                        className="ib-icon-btn danger"
                        onClick={e => { e.stopPropagation(); removeStop(si) }}
                        title="Remove stop"
                      >
                        <FiTrash2 />
                      </button>
                      {openStops[si] ? <FiChevronUp /> : <FiChevronDown />}
                    </div>
                  </div>

                  {/* stop body */}
                  {(openStops[si] !== false && (openStops[si] || true)) && (
                    <div className="ib-stop-body">
                      <div className="ib-grid-2">
                        <div className="form-group">
                          <label className="form-label"><FiMapPin /> City *</label>
                          <input
                            className="form-input"
                            placeholder="Paris"
                            value={stop.city}
                            onChange={e => updateStop(si, 'city', e.target.value)}
                            required
                          />
                        </div>
                        <div className="form-group">
                          <label className="form-label">Country</label>
                          <input
                            className="form-input"
                            placeholder="France"
                            value={stop.country}
                            onChange={e => updateStop(si, 'country', e.target.value)}
                          />
                        </div>
                        <div className="form-group">
                          <label className="form-label">Arrival Date *</label>
                          <input
                            type="date"
                            className="form-input"
                            value={stop.arrival_date}
                            min={startDate}
                            max={endDate}
                            onChange={e => updateStop(si, 'arrival_date', e.target.value)}
                            required
                          />
                        </div>
                        <div className="form-group">
                          <label className="form-label">Departure Date *</label>
                          <input
                            type="date"
                            className="form-input"
                            value={stop.departure_date}
                            min={stop.arrival_date || startDate}
                            max={endDate}
                            onChange={e => updateStop(si, 'departure_date', e.target.value)}
                            required
                          />
                        </div>
                      </div>

                      {/* activities */}
                      <div className="ib-activities">
                        <div className="ib-activities-header">
                          <span className="ib-activities-title"><FiActivity /> Activities</span>
                          <button
                            type="button"
                            className="btn btn-ghost btn-sm"
                            onClick={() => addActivity(si)}
                          >
                            <FiPlus /> Add Activity
                          </button>
                        </div>

                        {stop.activities.length === 0 && (
                          <p className="ib-empty-msg" style={{ fontSize: '0.82rem' }}>
                            No activities yet for this stop.
                          </p>
                        )}

                        {stop.activities.map((act, ai) => (
                          <div key={act._key} className="ib-activity-row">
                            <div className="ib-activity-grid">
                              <div className="form-group">
                                <label className="form-label">Activity Name *</label>
                                <input
                                  className="form-input"
                                  placeholder="Eiffel Tower visit"
                                  value={act.name}
                                  onChange={e => updateActivity(si, ai, 'name', e.target.value)}
                                />
                              </div>
                              <div className="form-group">
                                <label className="form-label">Type</label>
                                <select
                                  className="form-input"
                                  value={act.activity_type}
                                  onChange={e => updateActivity(si, ai, 'activity_type', e.target.value)}
                                >
                                  {ACTIVITY_TYPES.map(t => (
                                    <option key={t.value} value={t.value}>{t.label}</option>
                                  ))}
                                </select>
                              </div>
                              <div className="form-group">
                                <label className="form-label"><FiCalendar /> Date</label>
                                <input
                                  type="date"
                                  className="form-input"
                                  value={act.date}
                                  min={stop.arrival_date}
                                  max={stop.departure_date}
                                  onChange={e => updateActivity(si, ai, 'date', e.target.value)}
                                />
                              </div>
                              <div className="form-group">
                                <label className="form-label"><FiClock /> Start Time</label>
                                <input
                                  type="time"
                                  className="form-input"
                                  value={act.start_time}
                                  onChange={e => updateActivity(si, ai, 'start_time', e.target.value)}
                                />
                              </div>
                              <div className="form-group">
                                <label className="form-label">Duration (hrs)</label>
                                <input
                                  type="number"
                                  className="form-input"
                                  min="0.5"
                                  step="0.5"
                                  value={act.duration_hours}
                                  onChange={e => updateActivity(si, ai, 'duration_hours', e.target.value)}
                                />
                              </div>
                              <div className="form-group">
                                <label className="form-label"><FiDollarSign /> Est. Cost (₹)</label>
                                <input
                                  type="number"
                                  className="form-input"
                                  min="0"
                                  value={act.estimated_cost}
                                  onChange={e => updateActivity(si, ai, 'estimated_cost', e.target.value)}
                                />
                              </div>
                              <div className="form-group ib-act-desc">
                                <label className="form-label">Notes</label>
                                <input
                                  className="form-input"
                                  placeholder="Optional notes..."
                                  value={act.description}
                                  onChange={e => updateActivity(si, ai, 'description', e.target.value)}
                                />
                              </div>
                            </div>
                            <button
                              type="button"
                              className="ib-remove-act"
                              onClick={() => removeActivity(si, ai)}
                              title="Remove activity"
                            >
                              <FiTrash2 />
                            </button>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>

            {/* budget preview */}
            {totalActivityCost > 0 && (
              <div className="ib-budget-preview">
                <FiDollarSign />
                <span>Estimated activity cost:</span>
                <strong>₹{totalActivityCost.toLocaleString('en-IN')}</strong>
              </div>
            )}

            {/* submit */}
            <div className="ib-form-footer">
              <button type="button" className="btn btn-outline" onClick={resetForm}>
                Cancel
              </button>
              <button type="submit" className="btn btn-primary" disabled={saving}>
                {saving ? (
                  <><span className="ib-spinner" /> Saving...</>
                ) : (
                  <><FiSave /> Save Itinerary</>
                )}
              </button>
            </div>
          </form>
        )}

        {/* ── Saved trips list ──────────────────────────────────────────────── */}
        <div className="ib-trips-section">
          <h2 className="ib-trips-heading">
            {loading ? 'Loading...' : trips.length === 0 ? 'No trips yet' : `Your Trips (${trips.length})`}
          </h2>

          {loading && <div className="ib-loading"><span className="ib-spinner" /> Loading trips...</div>}

          {!loading && trips.length === 0 && !showForm && (
            <div className="ib-empty-state card">
              <div className="ib-empty-icon"><MdFlight size={48} /></div>
              <h3>No itineraries yet</h3>
              <p>Start planning your next adventure by clicking "New Itinerary".</p>
              <button className="btn btn-primary" onClick={() => setShowForm(true)}>
                <FiPlus /> Create First Trip
              </button>
            </div>
          )}

          <div className="ib-trips-grid">
            {trips.map(trip => (
              <div key={trip.id} className="ib-trip-card card">
                <div className="ib-trip-badge">
                  {trip.is_public ? <><FiGlobe /> Public</> : <><FiLock /> Private</>}
                </div>
                <h3 className="ib-trip-name">{trip.name}</h3>
                <div className="ib-trip-dates">
                  <FiCalendar />
                  {trip.start_date} → {trip.end_date}
                  <span className="ib-trip-days">
                    ({tripDays(trip.start_date, trip.end_date)} days)
                  </span>
                </div>
                {trip.description && (
                  <p className="ib-trip-desc">{trip.description}</p>
                )}
                <div className="ib-trip-meta">
                  <span><FiMapPin /> {trip.stop_count ?? 0} stops</span>
                  {trip.budget_total && (
                    <span><FiDollarSign /> ₹{Number(trip.budget_total).toLocaleString('en-IN')}</span>
                  )}
                </div>
                <div className="ib-trip-footer">
                  <Link to={`/itinerary/${trip.id}`} className="btn btn-outline btn-sm">
                    <FiEye /> View
                  </Link>
                  <button
                    className="btn btn-ghost btn-sm ib-del-btn"
                    onClick={() => handleDelete(trip.id)}
                  >
                    <FiTrash2 /> Delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>

      </div>
    </div>
  )
}
