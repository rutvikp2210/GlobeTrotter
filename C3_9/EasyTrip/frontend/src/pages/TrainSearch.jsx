import { useState, useEffect } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { trainsAPI, bookingsAPI } from '../api'
import { useAuth } from '../context/AuthContext'
import toast from 'react-hot-toast'
import { MdTrain } from 'react-icons/md'
import { FiMapPin, FiCalendar, FiUsers, FiFilter, FiClock, FiArrowRight } from 'react-icons/fi'
import { buildPassengers } from '../utils/passengers'
import AutocompleteInput from '../components/AutocompleteInput'
import './SearchPage.css'

const CLASS_LABELS = { SL: 'Sleeper', '3A': 'AC 3 Tier', '2A': 'AC 2 Tier', '1A': 'AC First', CC: 'Chair Car', EC: 'Exec. Chair Car', '2S': 'Second Sitting' }

export default function TrainSearch() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const { isAuthenticated, user } = useAuth()

  const [form, setForm] = useState({
    origin: searchParams.get('origin') || '',
    destination: searchParams.get('destination') || '',
    date: searchParams.get('date') || '',
    passengers: '1',
    travel_class: '',
  })
  const [trains, setTrains] = useState([])
  const [loading, setLoading] = useState(false)
  const [searched, setSearched] = useState(false)
  const [bookingTrain, setBookingTrain] = useState(null)
  const [selectedClass, setSelectedClass] = useState({})
  const [stations, setStations] = useState([])

  const stationSuggestions = stations.map(s => ({
    label: `${s.city} (${s.code})`,
    sublabel: s.name,
    value: s.code,
  }))

  useEffect(() => {
    trainsAPI.getStations('').then(r => setStations(r.data.results || r.data || [])).catch(() => {})
  }, [])

  const handleSearch = async (e) => {
    e?.preventDefault()
    if (!form.origin || !form.destination) {
      toast.error('Please enter origin and destination stations')
      return
    }
    if (!form.date) {
      toast.error('Please select a journey date')
      return
    }
    setLoading(true)
    setSearched(true)
    try {
      const params = {}
      if (form.origin) params.origin = form.origin
      if (form.destination) params.destination = form.destination
      if (form.date) params.date = form.date
      if (form.travel_class) params.travel_class = form.travel_class
      const res = await trainsAPI.search(params)
      setTrains(res.data.results || res.data || [])
    } catch {
      toast.error('Search failed')
      setTrains([])
    } finally {
      setLoading(false)
    }
  }

  const handleBook = async (train) => {
    if (!isAuthenticated) { toast.error('Please log in'); navigate('/login'); return }
    if (!form.date) { toast.error('Please select a journey date'); return }
    const classId = selectedClass[train.id] || train.classes?.[0]?.id
    if (!classId) { toast.error('No class available for this train'); return }

    setBookingTrain(train.id)
    try {
      const res = await bookingsAPI.createTrain({
        train_id: train.id,
        train_class_id: classId,
        journey_date: form.date,
        passengers: buildPassengers(form.passengers, user),
      })
      // No success toast — confirmation shown after payment
      navigate(`/bookings/${res.data.booking_id || res.data.id}`)
    } catch (err) {
      toast.error(err.response?.data?.error || err.response?.data?.non_field_errors?.[0] || 'Booking failed')
    } finally {
      setBookingTrain(null)
    }
  }

  const formatTime = (dt) => dt ? new Date(dt).toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', hour12: true }) : ''

  // Show the user's searched date on cards (trains run daily — date is schedule, not fixed)
  const searchedDateLabel = form.date
    ? new Date(form.date + 'T00:00:00').toLocaleDateString('en-IN', { weekday: 'short', day: '2-digit', month: 'short', year: 'numeric' })
    : ''

  return (
    <div className="search-page">
      <div className="search-hero" style={{ background: 'linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%)' }}>
        <div className="search-hero__bg" />
        <div className="container search-hero__content">
          <h1><MdTrain /> Search Trains</h1>
          <p>Comfortable rail journeys across India</p>
        </div>
      </div>

      <div className="container search-layout">
        <div className="search-panel glass">
          <h3 className="panel-title"><FiFilter /> Search Filters</h3>
          <form onSubmit={handleSearch} className="panel-form">
            <div className="form-group">
              <label className="form-label">From Station</label>
              <AutocompleteInput
                value={form.origin}
                onChange={v => setForm(p => ({ ...p, origin: v }))}
                suggestions={stationSuggestions}
                placeholder="e.g. Delhi or NDLS"
                icon={<FiMapPin />}
              />
            </div>
            <div className="form-group">
              <label className="form-label">To Station</label>
              <AutocompleteInput
                value={form.destination}
                onChange={v => setForm(p => ({ ...p, destination: v }))}
                suggestions={stationSuggestions}
                placeholder="e.g. Mumbai or CSTM"
                icon={<FiMapPin />}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Date *</label>
              <div className="input-icon-wrap">
                <FiCalendar className="input-icon" />
                <input
                  type="date"
                  className="form-input"
                  value={form.date}
                  onChange={e => setForm(p => ({ ...p, date: e.target.value }))}
                  min={new Date().toISOString().split('T')[0]}
                  required
                  style={{ paddingLeft: '2.5rem' }}
                />
              </div>
            </div>
            <div className="form-group">
              <label className="form-label">Passengers</label>
              <input
                type="number" min="1" max="6"
                className="form-input"
                value={form.passengers}
                onChange={e => setForm(p => ({ ...p, passengers: e.target.value }))}
              />
            </div>
            <div className="form-group">
              <label className="form-label">Class</label>
              <select className="form-input" value={form.travel_class} onChange={e => setForm(p => ({ ...p, travel_class: e.target.value }))}>
                <option value="">All Classes</option>
                <option value="SL">Sleeper (SL)</option>
                <option value="3A">AC 3 Tier (3A)</option>
                <option value="2A">AC 2 Tier (2A)</option>
                <option value="1A">AC First (1A)</option>
              </select>
            </div>
            <button type="submit" className="btn btn-primary w-full" disabled={loading}>
              {loading ? 'Searching...' : <><MdTrain /> Search Trains</>}
            </button>
          </form>
        </div>

        <div className="results-area">
          {trains.length > 0 && (
            <div className="sort-bar glass">
              <span className="results-count">{trains.length} trains found</span>
              {searchedDateLabel && (
                <span style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginLeft: '0.75rem' }}>
                  <FiCalendar size={12} style={{ marginRight: 4 }} />{searchedDateLabel}
                </span>
              )}
            </div>
          )}
          {loading && <div className="loading-container"><div className="spinner" /><p>Searching trains...</p></div>}
          {!loading && searched && trains.length === 0 && (
            <div className="empty-state card"><MdTrain size={48} style={{ opacity: 0.3, marginBottom: '1rem' }} /><h3>No trains found</h3><p>Try different stations or dates</p></div>
          )}
          {!loading && !searched && (
            <div className="empty-state card"><MdTrain size={48} style={{ opacity: 0.3, marginBottom: '1rem' }} /><h3>Search for trains</h3><p>Enter your departure and arrival stations</p></div>
          )}

          {!loading && trains.map(train => {
            const chosenClassId = selectedClass[train.id] || train.classes?.[0]?.id
            const chosenClass = train.classes?.find(c => c.id === chosenClassId)
            return (
            <div key={train.id} className="result-card card animate-fadeInUp">
              <div className="transport-card">
                <div className="transport-info">
                  <h4>{train.name}</h4>
                  <p>#{train.train_number}</p>
                  <p style={{ marginTop: '0.5rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                    {train.train_type || 'Express'}
                  </p>
                </div>
                <div className="transport-route">
                  <div className="transport-stop">
                    <p className="time">{(train.departure_time || '').slice(0, 5)}</p>
                    <p className="code">{train.origin_code}</p>
                    <p className="city">{train.origin_name}</p>
                    {searchedDateLabel && (
                      <p style={{ fontSize: '0.68rem', color: 'var(--text-muted)', marginTop: '0.15rem' }}>{searchedDateLabel}</p>
                    )}
                  </div>
                  <div className="transport-mid">
                    <p className="transport-duration"><FiClock size={12} /> Direct</p>
                    <div className="transport-line" />
                    <p className="transport-avail">Daily</p>
                  </div>
                  <div className="transport-stop">
                    <p className="time">{(train.arrival_time || '').slice(0, 5)}</p>
                    <p className="code">{train.destination_code}</p>
                    <p className="city">{train.destination_name}</p>
                    {searchedDateLabel && (
                      <p style={{ fontSize: '0.68rem', color: 'var(--text-muted)', marginTop: '0.15rem' }}>{searchedDateLabel}</p>
                    )}
                  </div>
                </div>
                <div>
                  {train.classes?.length > 0 && (
                    <select
                      className="form-input"
                      style={{ marginBottom: '0.5rem', padding: '0.4rem 0.6rem', fontSize: '0.8rem' }}
                      value={chosenClassId || ''}
                      onChange={e => setSelectedClass(p => ({ ...p, [train.id]: parseInt(e.target.value) }))}
                    >
                      {train.classes.map(c => (
                        <option key={c.id} value={c.id} disabled={c.available_seats === 0}>
                          {CLASS_LABELS[c.class_code] || c.class_code} · ₹{Number(c.price).toLocaleString('en-IN')} ({c.available_seats} left)
                        </option>
                      ))}
                    </select>
                  )}
                  <p className="price price-highlight">₹{Number(chosenClass?.price || 0).toLocaleString('en-IN')}</p>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>per person</p>
                </div>
                <button
                  className="btn btn-primary"
                  onClick={() => handleBook(train)}
                  disabled={bookingTrain === train.id || !train.classes?.length}
                >
                  {bookingTrain === train.id ? 'Booking...' : 'Book'} <FiArrowRight />
                </button>
              </div>
            </div>
          )})}
        </div>
      </div>
    </div>
  )
}
