import { useState, useEffect } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { flightsAPI, bookingsAPI } from '../api'
import { useAuth } from '../context/AuthContext'
import { buildPassengers } from '../utils/passengers'
import toast from 'react-hot-toast'
import { MdFlight, MdFlightTakeoff, MdFlightLand } from 'react-icons/md'
import { FiCalendar, FiUsers, FiClock, FiFilter, FiArrowRight, FiRefreshCw } from 'react-icons/fi'
import { BsLuggage, BsCupHot } from 'react-icons/bs'
import AutocompleteInput from '../components/AutocompleteInput'
import './SearchPage.css'

const AIRLINE_COLORS = {
  AI: '#e63946', '6E': '#6d28d9', SG: '#d97706',
  UK: '#0891b2', G8: '#059669', IX: '#dc2626',
}

const CABINS = [
  { value: 'ECONOMY', label: 'Economy' },
  { value: 'PREMIUM_ECONOMY', label: 'Premium Economy' },
  { value: 'BUSINESS', label: 'Business' },
  { value: 'FIRST', label: 'First Class' },
]

export default function FlightSearch() {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const { isAuthenticated, user } = useAuth()

  const [form, setForm] = useState({
    origin:      searchParams.get('origin') || '',
    destination: searchParams.get('destination') || '',
    date:        searchParams.get('date') || '',
    passengers:  searchParams.get('passengers') || '1',
    cabin_class: 'ECONOMY',
  })
  const [flights, setFlights]         = useState([])
  const [loading, setLoading]         = useState(false)
  const [searched, setSearched]       = useState(false)
  const [sortBy, setSortBy]           = useState('price')
  const [airports, setAirports]       = useState([])
  const [bookingFlight, setBookingFlight] = useState(null)

  const airportSuggestions = airports.map(a => ({
    label: `${a.city} (${a.code})`,
    sublabel: a.name,
    value: a.code,
  }))

  useEffect(() => {
    flightsAPI.getAirports('').then(r => setAirports(r.data.results || r.data || [])).catch(() => {})
  }, [])

  const handleSearch = async (e) => {
    e?.preventDefault()
    if (!form.origin || !form.destination) {
      toast.error('Please enter origin and destination')
      return
    }
    if (!form.date) {
      toast.error('Please select a travel date')
      return
    }
    setLoading(true)
    setSearched(true)
    try {
      const params = {
        origin:      form.origin,
        destination: form.destination,
        date:        form.date,
        passengers:  form.passengers,
        cabin_class: form.cabin_class,
      }
      const res = await flightsAPI.search(params)
      setFlights(res.data.results || res.data || [])
    } catch {
      toast.error('Search failed. Please try again.')
      setFlights([])
    } finally {
      setLoading(false)
    }
  }

  const handleBook = async (flight) => {
    if (!isAuthenticated) { toast.error('Please log in to book flights'); navigate('/login'); return }
    setBookingFlight(flight.id)
    try {
      const res = await bookingsAPI.createFlight({
        flight_id:   flight.id,
        passengers:  buildPassengers(form.passengers, user),
        cabin_class: form.cabin_class,
      })
      // No success toast here — confirmation shown after payment
      navigate(`/bookings/${res.data.booking_id || res.data.id}`)
    } catch (err) {
      toast.error(err.response?.data?.detail || err.response?.data?.error || 'Booking failed')
    } finally {
      setBookingFlight(null)
    }
  }

  const sortedFlights = [...flights].sort((a, b) => {
    if (sortBy === 'price')     return parseFloat(a.current_price) - parseFloat(b.current_price)
    if (sortBy === 'duration')  return (a.duration || '').localeCompare(b.duration || '')
    if (sortBy === 'departure') return new Date(a.departure_time) - new Date(b.departure_time)
    return 0
  })

  const fmtTime = (dt) => dt
    ? new Date(dt).toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', hour12: true })
    : '--'

  // Show the user's searched date on all cards (demo data has fixed stored dates)
  const searchedDateLabel = form.date
    ? new Date(form.date + 'T00:00:00').toLocaleDateString('en-IN', { weekday: 'short', day: '2-digit', month: 'short', year: 'numeric' })
    : ''

  const fmtDate = (dt) => dt
    ? new Date(dt).toLocaleDateString('en-IN', { weekday: 'short', day: '2-digit', month: 'short', year: 'numeric' })
    : ''

  const today = new Date().toISOString().split('T')[0]

  // display the selected date in a nice format
  const selectedDateLabel = form.date
    ? new Date(form.date).toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })
    : null

  return (
    <div className="search-page">
      <div className="search-hero">
        <div className="search-hero__bg" />
        <div className="container search-hero__content">
          <h1><MdFlight /> Search Flights</h1>
          <p>Find the best deals on thousands of routes</p>
        </div>
      </div>

      <div className="container search-layout">
        {/* Search Panel */}
        <div className="search-panel glass">
          <h3 className="panel-title"><FiFilter /> Search Filters</h3>
          <form onSubmit={handleSearch} className="panel-form">

            <div className="form-group">
              <label className="form-label">From *</label>
              <AutocompleteInput
                value={form.origin}
                onChange={v => setForm(p => ({ ...p, origin: v.toUpperCase() }))}
                suggestions={airportSuggestions}
                placeholder="City or code (e.g. DEL)"
                icon={<MdFlightTakeoff />}
              />
            </div>

            <div className="form-group">
              <label className="form-label">To *</label>
              <AutocompleteInput
                value={form.destination}
                onChange={v => setForm(p => ({ ...p, destination: v.toUpperCase() }))}
                suggestions={airportSuggestions}
                placeholder="City or code (e.g. BOM)"
                icon={<MdFlightLand />}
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
                  min={today}
                  style={{ paddingLeft: '2.5rem' }}
                  required
                />
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">Passengers</label>
              <div className="input-icon-wrap">
                <FiUsers className="input-icon" />
                <input
                  type="number" min="1" max="9"
                  className="form-input"
                  value={form.passengers}
                  onChange={e => setForm(p => ({ ...p, passengers: e.target.value }))}
                  style={{ paddingLeft: '2.5rem' }}
                />
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">Cabin Class</label>
              <select className="form-input" value={form.cabin_class}
                onChange={e => setForm(p => ({ ...p, cabin_class: e.target.value }))}>
                {CABINS.map(c => <option key={c.value} value={c.value}>{c.label}</option>)}
              </select>
            </div>

            <button type="submit" className="btn btn-primary w-full" disabled={loading}>
              {loading
                ? <><div className="spinner" style={{ width: 16, height: 16, borderWidth: 2 }} /> Searching...</>
                : <><MdFlight /> Search Flights</>}
            </button>
          </form>
        </div>

        {/* Results */}
        <div className="results-area">

          {/* Sort bar + date header */}
          {flights.length > 0 && (
            <div className="sort-bar glass" style={{ flexDirection: 'column', alignItems: 'flex-start', gap: '0.5rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', width: '100%', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
                <div>
                  <span className="results-count">{flights.length} flights found</span>
                  {selectedDateLabel && (
                    <span style={{ marginLeft: '0.75rem', fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                      <FiCalendar size={12} style={{ marginRight: 4 }} />{selectedDateLabel}
                    </span>
                  )}
                  <span style={{ marginLeft: '0.75rem', fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                    {form.origin} → {form.destination} · {form.passengers} pax · {form.cabin_class.replace('_', ' ')}
                  </span>
                </div>
                <div className="sort-options">
                  <span>Sort:</span>
                  {['price', 'duration', 'departure'].map(opt => (
                    <button key={opt}
                      className={`sort-btn ${sortBy === opt ? 'sort-btn--active' : ''}`}
                      onClick={() => setSortBy(opt)}>
                      {opt.charAt(0).toUpperCase() + opt.slice(1)}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          )}

          {loading && <div className="loading-container"><div className="spinner" /><p>Searching best flights...</p></div>}

          {!loading && searched && flights.length === 0 && (
            <div className="empty-state card">
              <MdFlight size={48} style={{ opacity: 0.3, marginBottom: '1rem' }} />
              <h3>No flights found</h3>
              <p>Try different dates, airports, or cabin class</p>
            </div>
          )}

          {!loading && !searched && (
            <div className="empty-state card">
              <MdFlight size={48} style={{ opacity: 0.3, marginBottom: '1rem' }} />
              <h3>Search for flights</h3>
              <p>Enter origin, destination and date above</p>
            </div>
          )}

          {/* Flight Cards */}
          {!loading && sortedFlights.map(flight => {
            // FlightListSerializer returns flat fields: airline_name, airline_code, origin_code, etc.
            const airlineName = flight.airline_name || flight.airline?.name || 'Unknown'
            const airlineCode = flight.airline_code || flight.airline?.code || '?'
            const originCode  = flight.origin_code  || flight.origin?.code  || ''
            const originCity  = flight.origin_city  || flight.origin?.city  || ''
            const destCode    = flight.destination_code || flight.destination?.code || ''
            const destCity    = flight.destination_city || flight.destination?.city || ''
            const logoColor   = AIRLINE_COLORS[airlineCode] || '#6366f1'

            return (
              <div key={flight.id} className="result-card card animate-fadeInUp">
                <div className="flight-card-main">

                  {/* Airline */}
                  <div className="airline-info">
                    <div className="airline-logo" style={{ background: logoColor, color: '#fff', fontWeight: 700, fontSize: '0.75rem' }}>
                      {airlineCode}
                    </div>
                    <div>
                      <p className="airline-name">{airlineName}</p>
                      <p className="flight-number">{flight.flight_number}</p>
                    </div>
                  </div>

                  {/* Route + Date */}
                  <div className="flight-route">
                    <div className="flight-point">
                      <p className="flight-time">{fmtTime(flight.departure_time)}</p>
                      <p className="flight-code">{originCode}</p>
                      <p className="flight-city">{originCity}</p>
                      <p style={{ fontSize: '0.68rem', color: 'var(--text-muted)', marginTop: '0.15rem' }}>
                        {searchedDateLabel}
                      </p>
                    </div>
                    <div className="flight-middle">
                      <p className="flight-duration"><FiClock /> {flight.duration}</p>
                      <div className="flight-line">
                        <div className="flight-line-dot" />
                        <div className="flight-line-bar" />
                        <MdFlight className="flight-plane-icon" />
                        <div className="flight-line-bar" />
                        <div className="flight-line-dot" />
                      </div>
                      <p className="flight-stops">Non-stop</p>
                    </div>
                    <div className="flight-point flight-point--right">
                      <p className="flight-time">{fmtTime(flight.arrival_time)}</p>
                      <p className="flight-code">{destCode}</p>
                      <p className="flight-city">{destCity}</p>
                      <p style={{ fontSize: '0.68rem', color: 'var(--text-muted)', marginTop: '0.15rem' }}>
                        {searchedDateLabel}
                      </p>
                    </div>
                  </div>

                  {/* Tags */}
                  <div className="flight-tags">
                    {flight.meal_included  && <span className="chip"><BsCupHot /> Meal</span>}
                    {flight.is_refundable  && <span className="chip"><FiRefreshCw /> Refundable</span>}
                    <span className="chip"><BsLuggage /> {flight.baggage_allowance}</span>
                  </div>

                  {/* Price */}
                  <div className="flight-price-section">
                    <div>
                      <p className="cabin-class-label">{flight.cabin_class?.replace('_', ' ')}</p>
                      <p className="price price-highlight">₹{Number(flight.current_price).toLocaleString('en-IN')}</p>
                      <p className="per-person-label">per person</p>
                    </div>
                    <button
                      className="btn btn-primary"
                      onClick={() => handleBook(flight)}
                      disabled={bookingFlight === flight.id || flight.available_seats === 0}
                    >
                      {bookingFlight === flight.id ? 'Booking...' : flight.available_seats === 0 ? 'Sold Out' : 'Book Now'}
                      {bookingFlight !== flight.id && flight.available_seats > 0 && <FiArrowRight />}
                    </button>
                    {flight.available_seats > 0 && flight.available_seats <= 5 && (
                      <p className="urgency-text">Only {flight.available_seats} seats left!</p>
                    )}
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
