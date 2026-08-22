import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { hotelsAPI, bookingsAPI } from '../api'
import { useAuth } from '../context/AuthContext'
import toast from 'react-hot-toast'
import { MdHotel } from 'react-icons/md'
import { FiMapPin, FiStar, FiCalendar, FiUsers, FiCheck, FiArrowLeft } from 'react-icons/fi'
import { BsStarFill } from 'react-icons/bs'
import './HotelDetail.css'

export default function HotelDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { isAuthenticated } = useAuth()

  const [hotel, setHotel] = useState(null)
  const [rooms, setRooms] = useState([])
  const [loading, setLoading] = useState(true)
  const [bookingRoom, setBookingRoom] = useState(null)
  const [bookForm, setBookForm] = useState({ check_in: '', check_out: '', guests: 1, room_type: '' })
  const [selectedRoom, setSelectedRoom] = useState(null)

  useEffect(() => {
    Promise.all([
      hotelsAPI.getDetail(id),
      hotelsAPI.getRooms(id),
    ]).then(([hotelRes, roomRes]) => {
      setHotel(hotelRes.data)
      setRooms(roomRes.data.results || roomRes.data || [])
    }).catch(() => toast.error('Failed to load hotel')).finally(() => setLoading(false))
  }, [id])

  const handleBook = async () => {
    if (!isAuthenticated) {
      toast.error('Please log in to book')
      navigate('/login')
      return
    }
    if (!selectedRoom || !bookForm.check_in || !bookForm.check_out) {
      toast.error('Please select a room and dates')
      return
    }
    setBookingRoom(selectedRoom)
    try {
      const res = await bookingsAPI.createHotel({
        hotel_id: hotel.id,
        room_type_id: selectedRoom,
        check_in: bookForm.check_in,
        check_out: bookForm.check_out,
        guests: parseInt(bookForm.guests) || 1,
        rooms: 1,
      })
      toast.success('Hotel booked successfully!')
      navigate(`/bookings/${res.data.booking_id || res.data.id}`)
    } catch (err) {
      toast.error(err.response?.data?.error || 'Booking failed')
    } finally {
      setBookingRoom(null)
    }
  }

  const renderStars = (count) => Array.from({ length: count }, (_, i) => (
    <BsStarFill key={i} style={{ color: '#fbbf24', fontSize: '0.9rem' }} />
  ))

  const today = new Date().toISOString().split('T')[0]

  if (loading) return <div className="loading-container"><div className="spinner" /><p>Loading hotel...</p></div>
  if (!hotel) return <div className="empty-state">Hotel not found</div>

  return (
    <div className="hotel-detail">
      {/* Hero Banner */}
      <div className="hotel-detail-hero" style={{
        backgroundImage: `url(${hotel.thumbnail})`,
        backgroundSize: 'cover',
        backgroundPosition: 'center',
        position: 'relative',
      }}>
        <div className="hotel-detail-hero-bg" style={{ background: 'linear-gradient(to bottom, rgba(0,0,0,0.4), rgba(0,0,0,0.75))', position: 'absolute', inset: 0 }} />
        <div className="container">
          <button className="btn btn-ghost back-btn" onClick={() => navigate(-1)}>
            <FiArrowLeft /> Back
          </button>
          <div className="hotel-detail-header">
            <div>
              <div className="stars">{renderStars(hotel.star_rating)}</div>
              <h1>{hotel.name}</h1>
              <p className="hotel-detail-location">
                <FiMapPin /> {hotel.address}, {hotel.city}, {hotel.state}
              </p>
              <div className="hotel-detail-badges">
                <span className="badge badge-primary">{hotel.property_type}</span>
                {hotel.avg_rating > 0 && (
                  <span className="badge badge-success"><FiStar /> {hotel.avg_rating} Rating</span>
                )}
                <span className="chip">Check-in: {hotel.check_in_time}</span>
                <span className="chip">Check-out: {hotel.check_out_time}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="container hotel-detail-layout">
        {/* Left: Details */}
        <div className="hotel-detail-main">
          {/* Description */}
          <div className="card hotel-section">
            <h2>About This Property</h2>
            <p className="hotel-description">{hotel.description}</p>
          </div>

          {/* Amenities */}
          {hotel.amenities?.length > 0 && (
            <div className="card hotel-section">
              <h2>Amenities</h2>
              <div className="amenities-grid">
                {hotel.amenities.map(a => (
                  <div key={a.id} className="amenity-item">
                    <FiCheck /> {a.name}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Rooms */}
          <div className="card hotel-section">
            <h2>Available Rooms</h2>
            <div className="rooms-list">
              {rooms.map(room => (
                <div
                  key={room.id}
                  className={`room-card ${selectedRoom === room.id ? 'room-card--selected' : ''}`}
                  onClick={() => setSelectedRoom(room.id)}
                >
                  <div className="room-header">
                    <div>
                      <h3>{room.name}</h3>
                      <p>{room.bed_type} · {room.max_occupancy} guests</p>
                    </div>
                    <div className="room-price">
                      <span className="price price-highlight">₹{Number(room.price_per_night).toLocaleString('en-IN')}</span>
                      <span className="per-night-label">/ night</span>
                    </div>
                  </div>
                  <div className="room-chips">
                    {room.includes_breakfast && <span className="chip">🍳 Breakfast</span>}
                    {room.is_refundable && <span className="chip">↩ Refundable</span>}
                    <span className="chip">{room.available_rooms} available</span>
                    {room.size_sqft && <span className="chip">{room.size_sqft} sqft</span>}
                  </div>
                  {selectedRoom === room.id && (
                    <div className="room-selected-indicator">✓ Selected</div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right: Booking panel */}
        <div className="hotel-booking-panel glass">
          <h3>Book This Hotel</h3>

          <div className="form-group">
            <label className="form-label">Check-in Date</label>
            <input
              type="date"
              className="form-input"
              value={bookForm.check_in}
              onChange={e => setBookForm(p => ({ ...p, check_in: e.target.value }))}
              min={today}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Check-out Date</label>
            <input
              type="date"
              className="form-input"
              value={bookForm.check_out}
              onChange={e => setBookForm(p => ({ ...p, check_out: e.target.value }))}
              min={bookForm.check_in || today}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Guests</label>
            <input
              type="number" min="1" max="10"
              className="form-input"
              value={bookForm.guests}
              onChange={e => setBookForm(p => ({ ...p, guests: e.target.value }))}
            />
          </div>

          {selectedRoom && (
            <div className="selected-room-summary">
              <p>Selected: <strong>{rooms.find(r => r.id === selectedRoom)?.name}</strong></p>
              <p className="price-highlight">
                ₹{Number(rooms.find(r => r.id === selectedRoom)?.price_per_night || 0).toLocaleString('en-IN')} / night
              </p>
            </div>
          )}

          <button
            className="btn btn-primary w-full"
            onClick={handleBook}
            disabled={!!bookingRoom}
            style={{ marginTop: '1rem' }}
          >
            {bookingRoom ? 'Booking...' : 'Book Now'}
          </button>

          {!isAuthenticated && (
            <p className="login-hint">
              <a href="/login" style={{ color: 'var(--primary-light)' }}>Log in</a> to book this hotel
            </p>
          )}
        </div>
      </div>
    </div>
  )
}
