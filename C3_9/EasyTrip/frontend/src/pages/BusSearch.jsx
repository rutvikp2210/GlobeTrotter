import { useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { busesAPI, bookingsAPI } from '../api'
import { useAuth } from '../context/AuthContext'
import toast from 'react-hot-toast'
import { MdDirectionsBus } from 'react-icons/md'
import { FiMapPin, FiCalendar, FiFilter, FiClock, FiArrowRight } from 'react-icons/fi'
import { buildPassengers } from '../utils/passengers'
import AutocompleteInput from '../components/AutocompleteInput'
import './SearchPage.css'

const BUS_CITIES = [
  'Delhi','Mumbai','Pune','Jaipur','Agra','Chandigarh','Lucknow',
  'Bangalore','Hyderabad','Chennai','Kolkata','Ahmedabad','Surat',
  'Goa','Manali','Rishikesh','Haridwar','Dehradun','Shimla',
  'Nagpur','Bhopal','Indore','Varanasi','Patna','Ranchi',
  'Bhubaneswar','Kochi','Coimbatore','Madurai','Visakhapatnam',
].map(c => ({ label: c, sublabel: 'India', value: c }))

export default function BusSearch() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const { isAuthenticated, user } = useAuth()

  const [form, setForm] = useState({
    origin:      searchParams.get('origin') || '',
    destination: searchParams.get('destination') || '',
    date:        searchParams.get('date') || '',
    seats:       '1',
  })
  const [buses, setBuses]         = useState([])
  const [loading, setLoading]     = useState(false)
  const [searched, setSearched]   = useState(false)
  const [bookingBus, setBookingBus] = useState(null)

  const handleSearch = async (e) => {
    e?.preventDefault()
    if (!form.origin || !form.destination) {
      toast.error('Please enter origin and destination cities')
      return
    }
    if (!form.date) {
      toast.error('Please select a travel date')
      return
    }
    setLoading(true)
    setSearched(true)
    try {
      const res = await busesAPI.search({
        origin:      form.origin,
        destination: form.destination,
        date:        form.date,
      })
      setBuses(res.data.results || res.data || [])
    } catch {
      toast.error('Search failed')
      setBuses([])
    } finally {
      setLoading(false)
    }
  }

  const handleBook = async (bus) => {
    if (!isAuthenticated) { toast.error('Please log in'); navigate('/login'); return }
    setBookingBus(bus.id)
    const numSeats = Math.max(1, parseInt(form.seats) || 1)
    try {
      const seatsRes = await busesAPI.getSeats(bus.id)
      const available = (seatsRes.data.results || seatsRes.data || []).filter(s => s.is_available)
      if (available.length < numSeats) { toast.error('Not enough seats available'); return }
      const seatNumbers   = available.slice(0, numSeats).map(s => s.seat_number)
      const journeyDate   = bus.departure_time ? bus.departure_time.split('T')[0] : form.date
      const res = await bookingsAPI.createBus({
        bus_id:         bus.id,
        journey_date:   journeyDate,
        passengers:     buildPassengers(numSeats, user),
        seat_numbers:   seatNumbers,
        boarding_point: bus.boarding_points?.[0] || bus.origin_city,
        dropping_point: bus.dropping_points?.[0] || bus.destination_city,
      })
      // No success toast — confirmation shown after payment
      navigate(`/bookings/${res.data.booking_id || res.data.id}`)
    } catch (err) {
      toast.error(err.response?.data?.error || 'Booking failed')
    } finally {
      setBookingBus(null)
    }
  }

  const fmt = (dt) => dt
    ? new Date(dt).toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', hour12: true })
    : '--'

  // Show user's searched date on cards — buses run daily, date is schedule not fixed
  const searchedDateLabel = form.date
    ? new Date(form.date + 'T00:00:00').toLocaleDateString('en-IN', { weekday: 'short', day: '2-digit', month: 'short', year: 'numeric' })
    : ''

  return (
    <div className="search-page">
      {/* Hero */}
      <div className="search-hero" style={{ background: 'linear-gradient(135deg,#0f172a 0%,#451a03 100%)' }}>
        <div className="search-hero__bg" />
        <div className="container search-hero__content">
          <h1><MdDirectionsBus /> Search Buses</h1>
          <p>Affordable &amp; comfortable bus travel across India</p>
        </div>
      </div>

      <div className="container search-layout">
        {/* Filters */}
        <div className="search-panel glass">
          <h3 className="panel-title"><FiFilter /> Search Filters</h3>
          <form onSubmit={handleSearch} className="panel-form">

            <div className="form-group">
              <label className="form-label">From</label>
              <AutocompleteInput
                value={form.origin}
                onChange={v => setForm(p => ({ ...p, origin: v }))}
                suggestions={BUS_CITIES}
                placeholder="e.g. Delhi, Mumbai"
                icon={<FiMapPin />}
              />
            </div>

            <div className="form-group">
              <label className="form-label">To</label>
              <AutocompleteInput
                value={form.destination}
                onChange={v => setForm(p => ({ ...p, destination: v }))}
                suggestions={BUS_CITIES}
                placeholder="e.g. Pune, Jaipur"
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
              <label className="form-label">Seats</label>
              <input
                type="number" min="1" max="6"
                className="form-input"
                value={form.seats}
                onChange={e => setForm(p => ({ ...p, seats: e.target.value }))}
              />
            </div>

            <button type="submit" className="btn btn-primary w-full" disabled={loading}>
              {loading
                ? <><div className="spinner" style={{ width: 16, height: 16, borderWidth: 2 }} /> Searching...</>
                : <><MdDirectionsBus /> Search Buses</>}
            </button>
          </form>
        </div>

        {/* Results */}
        <div className="results-area">
          {buses.length > 0 && (
            <div className="sort-bar glass">
              <span className="results-count">{buses.length} bus{buses.length !== 1 ? 'es' : ''} found</span>
              {searchedDateLabel && (
                <span style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginLeft: '0.75rem' }}>
                  <FiCalendar size={12} style={{ marginRight: 4 }} />{searchedDateLabel}
                </span>
              )}
            </div>
          )}

          {loading && (
            <div className="loading-container">
              <div className="spinner" /><p>Finding buses...</p>
            </div>
          )}

          {!loading && searched && buses.length === 0 && (
            <div className="empty-state card">
              <MdDirectionsBus size={48} style={{ opacity: 0.3, marginBottom: '1rem' }} />
              <h3>No buses found</h3>
              <p>Try different cities or leave destination empty to see all buses from origin</p>
            </div>
          )}

          {!loading && !searched && (
            <div className="empty-state card">
              <MdDirectionsBus size={48} style={{ opacity: 0.3, marginBottom: '1rem' }} />
              <h3>Search for buses</h3>
              <p>Enter your origin and destination cities above</p>
            </div>
          )}

          {!loading && buses.map(bus => (
            <div key={bus.id} className="result-card card animate-fadeInUp">
              <div className="transport-card">

                <div className="transport-info">
                  <h4>{bus.operator_name || 'Bus Service'}</h4>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                    {bus.bus_type?.replaceAll('_', ' ') || 'AC Sleeper'}
                  </p>
                  {bus.amenities?.length > 0 && (
                    <p style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '0.3rem' }}>
                      {(Array.isArray(bus.amenities)
                        ? bus.amenities
                        : String(bus.amenities).split(',')
                      ).join(' · ')}
                    </p>
                  )}
                </div>

                <div className="transport-route">
                  <div className="transport-stop">
                    <p className="time">{fmt(bus.departure_time)}</p>
                    <p className="city">{bus.origin_city}</p>
                    <p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                      {searchedDateLabel || ''}
                    </p>
                  </div>
                  <div className="transport-mid">
                    <p className="transport-duration"><FiClock size={12} /> {bus.duration || '--'}</p>
                    <div className="transport-line" />
                    <p className="transport-avail">{bus.available_seats} seats left</p>
                  </div>
                  <div className="transport-stop">
                    <p className="time">{fmt(bus.arrival_time)}</p>
                    <p className="city">{bus.destination_city}</p>
                    <p style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                      {searchedDateLabel || ''}
                    </p>
                  </div>
                </div>

                <div style={{ textAlign: 'right' }}>
                  <p className="price price-highlight">
                    ₹{Number(bus.price || 0).toLocaleString('en-IN')}
                  </p>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>per seat</p>
                </div>

                <button
                  className="btn btn-primary"
                  onClick={() => handleBook(bus)}
                  disabled={bookingBus === bus.id}
                >
                  {bookingBus === bus.id ? 'Booking...' : 'Book'} <FiArrowRight />
                </button>

              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
