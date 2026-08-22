import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { bookingsAPI } from '../api'
import toast from 'react-hot-toast'
import { FiBookOpen, FiArrowRight, FiX, FiCalendar, FiPackage } from 'react-icons/fi'
import { MdFlight, MdHotel, MdTrain, MdDirectionsBus } from 'react-icons/md'
import { BsSun } from 'react-icons/bs'
import './MyBookings.css'

const TYPE_ICONS = {
  FLIGHT: <MdFlight />,
  HOTEL: <MdHotel />,
  TRAIN: <MdTrain />,
  BUS: <MdDirectionsBus />,
  HOLIDAY: <BsSun />,
}

const STATUS_BADGES = {
  CONFIRMED: 'badge-success',
  PENDING: 'badge-warning',
  CANCELLED: 'badge-danger',
  COMPLETED: 'badge-primary',
}

export default function MyBookings() {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('ALL')
  const [cancelling, setCancelling] = useState(null)

  const fetchBookings = async () => {
    setLoading(true)
    try {
      const res = await bookingsAPI.list()
      setBookings(res.data.results || res.data || [])
    } catch {
      toast.error('Failed to load bookings')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchBookings() }, [])

  const handleCancel = async (bookingId) => {
    if (!window.confirm('Are you sure you want to cancel this booking?')) return
    setCancelling(bookingId)
    try {
      await bookingsAPI.cancel(bookingId)
      toast.success('Booking cancelled')
      fetchBookings()
    } catch (err) {
      toast.error(err.response?.data?.error || 'Cancellation failed')
    } finally {
      setCancelling(null)
    }
  }

  const FILTERS = ['ALL', 'CONFIRMED', 'PENDING', 'CANCELLED', 'COMPLETED']

  const filtered = filter === 'ALL' ? bookings : bookings.filter(b => b.status === filter)

  return (
    <div className="bookings-page">
      <div className="bookings-hero">
        <div className="bookings-hero-bg" />
        <div className="container bookings-hero-content">
          <h1><FiBookOpen /> My Bookings</h1>
          <p>Manage all your travel bookings in one place</p>
        </div>
      </div>

      <div className="container" style={{ padding: '1.5rem 1.5rem' }}>
        {/* Filter tabs */}
        <div className="tab-nav" style={{ marginBottom: '1.5rem', maxWidth: 600 }}>
          {FILTERS.map(f => (
            <button
              key={f}
              className={`tab-btn ${filter === f ? 'active' : ''}`}
              onClick={() => setFilter(f)}
            >
              {f === 'ALL' ? 'All' : f.charAt(0) + f.slice(1).toLowerCase()}
            </button>
          ))}
        </div>

        {/* Stats */}
        <div className="bookings-stats">
          {[
            { label: 'Total', count: bookings.length, color: 'var(--primary)' },
            { label: 'Confirmed', count: bookings.filter(b => b.status === 'CONFIRMED').length, color: 'var(--success)' },
            { label: 'Pending', count: bookings.filter(b => b.status === 'PENDING').length, color: 'var(--warning)' },
            { label: 'Cancelled', count: bookings.filter(b => b.status === 'CANCELLED').length, color: 'var(--danger)' },
          ].map(s => (
            <div key={s.label} className="booking-stat glass">
              <p className="booking-stat-count" style={{ color: s.color }}>{s.count}</p>
              <p className="booking-stat-label">{s.label}</p>
            </div>
          ))}
        </div>

        {/* Bookings list */}
        {loading ? (
          <div className="loading-container"><div className="spinner" /><p>Loading bookings...</p></div>
        ) : filtered.length === 0 ? (
          <div className="empty-state card">
            <FiPackage size={48} style={{ opacity: 0.3, marginBottom: '1rem' }} />
            <h3>{filter === 'ALL' ? 'No bookings yet' : `No ${filter.toLowerCase()} bookings`}</h3>
            <p>Start exploring and book your next trip!</p>
            <Link to="/" className="btn btn-primary" style={{ marginTop: '1rem' }}>Explore Now</Link>
          </div>
        ) : (
          <div className="bookings-list">
            {filtered.map(booking => (
              <div key={booking.id} className="booking-card card animate-fadeInUp">
                <div className="booking-card-header">
                  <div className="booking-type">
                    <div className="booking-type-icon">
                      {TYPE_ICONS[booking.booking_type] || <FiPackage />}
                    </div>
                    <div>
                      <h3 className="booking-title">
                        {booking.booking_type?.charAt(0) + (booking.booking_type?.slice(1) || '').toLowerCase()} Booking
                      </h3>
                      <p className="booking-id">#{booking.booking_id || booking.id}</p>
                    </div>
                  </div>
                  <span className={`badge ${STATUS_BADGES[booking.status] || 'badge-primary'}`}>
                    {booking.status}
                  </span>
                </div>

                <div className="divider" />

                <div className="booking-details">
                  <div className="booking-detail-item">
                    <FiCalendar size={14} />
                    <span>Booked: {new Date(booking.created_at || booking.booked_at).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}</span>
                  </div>
                  {booking.travel_date && (
                    <div className="booking-detail-item">
                      <FiCalendar size={14} />
                      <span>Travel: {new Date(booking.travel_date).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}</span>
                    </div>
                  )}
                </div>

                <div className="booking-card-footer">
                  <div>
                    <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Total Amount</p>
                    <p className="price price-highlight">₹{Number(booking.total_amount || booking.amount || 0).toLocaleString('en-IN')}</p>
                  </div>
                  <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                    {(booking.status === 'CONFIRMED' || booking.status === 'PENDING') && (
                      <button
                        className="btn btn-danger btn-sm"
                        onClick={() => handleCancel(booking.booking_id || booking.id)}
                        disabled={cancelling === (booking.booking_id || booking.id)}
                      >
                        <FiX /> {cancelling === (booking.booking_id || booking.id) ? 'Cancelling...' : 'Cancel'}
                      </button>
                    )}
                    <Link to={`/bookings/${booking.booking_id || booking.id}`} className="btn btn-outline btn-sm">
                      Details <FiArrowRight />
                    </Link>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
