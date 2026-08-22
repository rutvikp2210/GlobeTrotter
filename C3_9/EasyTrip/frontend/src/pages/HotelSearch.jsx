import { useState, useEffect } from 'react'
import { useNavigate, useSearchParams, Link } from 'react-router-dom'
import { hotelsAPI } from '../api'
import { MdHotel } from 'react-icons/md'
import { FiMapPin, FiCalendar, FiUsers, FiFilter, FiStar, FiArrowRight } from 'react-icons/fi'
import { BsStarFill } from 'react-icons/bs'
import toast from 'react-hot-toast'
import AutocompleteInput from '../components/AutocompleteInput'
import './SearchPage.css'

// Popular cities as static fallback suggestions
const CITY_SUGGESTIONS = [
  'Goa','Mumbai','Delhi','Jaipur','Manali','Kerala','Agra','Shimla',
  'Bangalore','Chennai','Hyderabad','Kolkata','Pune','Ahmedabad',
  'Udaipur','Varanasi','Rishikesh','Ooty','Darjeeling','Kochi',
  'Coorg','Mysore','Amritsar','Chandigarh','Bhopal','Indore',
].map(c => ({ label: c, sublabel: 'India', value: c }))

export default function HotelSearch() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()

  const [form, setForm] = useState({
    city: searchParams.get('city') || '',
    check_in: searchParams.get('check_in') || '',
    check_out: searchParams.get('check_out') || '',
    guests: searchParams.get('guests') || '1',
    star_rating: '',
  })
  const [hotels, setHotels] = useState([])
  const [loading, setLoading] = useState(false)
  const [searched, setSearched] = useState(false)
  // dynamic city suggestions from API results
  const [citySuggestions, setCitySuggestions] = useState(CITY_SUGGESTIONS)

  useEffect(() => {
    if (form.city) handleSearch()
    // load real cities from popular destinations
    hotelsAPI.getPopularDestinations()
      .then(r => {
        const dests = r.data.results || r.data || []
        if (dests.length) {
          setCitySuggestions(dests.map(d => ({
            label: d.city || d,
            sublabel: d.hotels ? `${d.hotels} hotels` : 'India',
            value: d.city || d,
          })))
        }
      }).catch(() => {})
  }, [])

  const handleSearch = async (e) => {
    e?.preventDefault()
    setLoading(true)
    setSearched(true)
    try {
      const params = {}
      if (form.city) params.city = form.city
      if (form.check_in) params.check_in = form.check_in
      if (form.check_out) params.check_out = form.check_out
      if (form.guests) params.guests = form.guests
      if (form.star_rating) params.star_rating = form.star_rating
      const res = await hotelsAPI.search(params)
      setHotels(res.data.results || res.data || [])
    } catch {
      toast.error('Search failed. Please try again.')
      setHotels([])
    } finally {
      setLoading(false)
    }
  }

  const renderStars = (count) => Array.from({ length: 5 }, (_, i) => (
    <BsStarFill key={i} style={{ color: i < count ? '#fbbf24' : 'rgba(255,255,255,0.15)', fontSize: '0.75rem' }} />
  ))

  const today = new Date().toISOString().split('T')[0]

  return (
    <div className="search-page">
      <div className="search-hero" style={{ background: 'linear-gradient(135deg, #0f172a 0%, #064e3b 100%)' }}>
        <div className="search-hero__bg" />
        <div className="container search-hero__content">
          <h1><MdHotel /> Search Hotels</h1>
          <p>Find the perfect stay for any occasion</p>
        </div>
      </div>

      <div className="container search-layout">
        {/* Filters Panel */}
        <div className="search-panel glass">
          <h3 className="panel-title"><FiFilter /> Search Filters</h3>
          <form onSubmit={handleSearch} className="panel-form">
            <div className="form-group">
              <label className="form-label">City / Destination</label>
              <AutocompleteInput
                value={form.city}
                onChange={v => setForm(p => ({ ...p, city: v }))}
                suggestions={citySuggestions}
                placeholder="e.g. Mumbai, Goa, Delhi"
                icon={<FiMapPin />}
              />
            </div>

            <div className="form-group">
              <label className="form-label">Check-in</label>
              <div className="input-icon-wrap">
                <FiCalendar className="input-icon" />
                <input
                  type="date"
                  className="form-input"
                  value={form.check_in}
                  onChange={e => setForm(p => ({ ...p, check_in: e.target.value }))}
                  min={today}
                  style={{ paddingLeft: '2.5rem' }}
                />
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">Check-out</label>
              <div className="input-icon-wrap">
                <FiCalendar className="input-icon" />
                <input
                  type="date"
                  className="form-input"
                  value={form.check_out}
                  onChange={e => setForm(p => ({ ...p, check_out: e.target.value }))}
                  min={form.check_in || today}
                  style={{ paddingLeft: '2.5rem' }}
                />
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">Guests</label>
              <div className="input-icon-wrap">
                <FiUsers className="input-icon" />
                <input
                  type="number" min="1" max="10"
                  className="form-input"
                  value={form.guests}
                  onChange={e => setForm(p => ({ ...p, guests: e.target.value }))}
                  style={{ paddingLeft: '2.5rem' }}
                />
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">Star Rating</label>
              <select
                className="form-input"
                value={form.star_rating}
                onChange={e => setForm(p => ({ ...p, star_rating: e.target.value }))}
              >
                <option value="">Any</option>
                {[5, 4, 3, 2, 1].map(s => (
                  <option key={s} value={s}>{s} Star</option>
                ))}
              </select>
            </div>

            <button type="submit" className="btn btn-primary w-full" disabled={loading}>
              {loading ? 'Searching...' : <><MdHotel /> Search Hotels</>}
            </button>
          </form>
        </div>

        {/* Results */}
        <div className="results-area">
          {hotels.length > 0 && (
            <div className="sort-bar glass">
              <span className="results-count">{hotels.length} hotels found</span>
            </div>
          )}

          {loading && (
            <div className="loading-container">
              <div className="spinner" />
              <p>Finding best hotels...</p>
            </div>
          )}

          {!loading && searched && hotels.length === 0 && (
            <div className="empty-state card">
              <MdHotel size={48} style={{ opacity: 0.3, marginBottom: '1rem' }} />
              <h3>No hotels found</h3>
              <p>Try a different city or adjust your filters</p>
            </div>
          )}

          {!loading && !searched && (
            <div className="empty-state card">
              <MdHotel size={48} style={{ opacity: 0.3, marginBottom: '1rem' }} />
              <h3>Search for hotels</h3>
              <p>Enter your destination and dates to find the best stays</p>
            </div>
          )}

          <div className="hotel-grid">
            {!loading && hotels.map(hotel => (
              <Link key={hotel.id} to={`/hotels/${hotel.id}`} className="hotel-card card">
                <div className="hotel-card-image">
                  <img
                    src={hotel.thumbnail}
                    alt={hotel.name}
                    style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                    onError={e => { e.target.src = 'https://images.unsplash.com/photo-1566073771259-6a8506099945?w=600&q=80' }}
                  />
                </div>
                <div>
                  <div className="hotel-card-stars">
                    {renderStars(hotel.star_rating)}
                  </div>
                  <h3 className="hotel-card-name">{hotel.name}</h3>
                  <p className="hotel-card-city"><FiMapPin size={12} /> {hotel.city}, {hotel.state}</p>
                </div>
                <div className="hotel-card-footer">
                  <div>
                    <p className="hotel-price-label">Starting from</p>
                    <p className="price price-highlight">
                      {hotel.min_price ? `₹${Number(hotel.min_price).toLocaleString('en-IN')}` : 'N/A'}
                    </p>
                    <p className="hotel-price-label">per night</p>
                  </div>
                  <div>
                    {hotel.avg_rating > 0 && (
                      <span className="badge badge-success">
                        <FiStar /> {hotel.avg_rating}
                      </span>
                    )}
                    <div className="btn btn-primary btn-sm" style={{ marginTop: '0.5rem' }}>
                      View <FiArrowRight />
                    </div>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
