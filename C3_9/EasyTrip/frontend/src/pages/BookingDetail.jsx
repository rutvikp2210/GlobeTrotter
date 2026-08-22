import { useState, useEffect } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { bookingsAPI, paymentsAPI, flightsAPI, hotelsAPI, trainsAPI, busesAPI, holidaysAPI, authAPI } from '../api'
import toast from 'react-hot-toast'
import {
  FiArrowLeft, FiCalendar, FiX, FiCreditCard, FiCheckCircle,
  FiMapPin, FiUsers, FiHash, FiPlusCircle,
} from 'react-icons/fi'
import { MdFlight, MdHotel, MdTrain, MdDirectionsBus, MdAccountBalanceWallet } from 'react-icons/md'
import { BsSun } from 'react-icons/bs'
import './MyBookings.css'
import './BookingDetail.css'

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
  FAILED: 'badge-danger',
}

const PAYMENT_METHODS = [
  { value: 'CARD', label: 'Card' },
  { value: 'UPI', label: 'UPI' },
  { value: 'NET_BANKING', label: 'Net Banking' },
  { value: 'WALLET', label: 'Wallet' },
]

const BANKS = ['HDFC Bank', 'ICICI Bank', 'State Bank of India', 'Axis Bank', 'Kotak Mahindra Bank']

function formatDate(d) {
  if (!d) return ''
  return new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
}

export default function BookingDetail() {
  const { id } = useParams()
  const navigate = useNavigate()

  const [booking, setBooking] = useState(null)
  const [extra, setExtra] = useState(null)
  const [loading, setLoading] = useState(true)
  const [cancelling, setCancelling] = useState(false)
  const [paying, setPaying] = useState(false)
  const [method, setMethod] = useState('CARD')
  const [payForm, setPayForm] = useState({
    card_number: '', card_expiry: '', card_cvv: '', card_name: '',
    upi_id: '', bank: '',
  })
  const [cardError, setCardError] = useState('')
  const [walletBalance, setWalletBalance] = useState(null)
  const [addingFunds, setAddingFunds] = useState(false)
  const [topupAmount, setTopupAmount] = useState('')
  const [showTopup, setShowTopup] = useState(false)

  // Format card number as XXXX XXXX XXXX XXXX (digits only)
  const handleCardNumber = (e) => {
    const digits = e.target.value.replace(/\D/g, '').slice(0, 16)
    const formatted = digits.match(/.{1,4}/g)?.join(' ') || digits
    setPayForm(p => ({ ...p, card_number: formatted }))
    if (digits.length > 0 && digits.length < 16) {
      setCardError('Card number must be 16 digits')
    } else {
      setCardError('')
    }
  }

  const fetchBooking = async () => {
    setLoading(true)
    try {
      const res = await bookingsAPI.getDetail(id)
      setBooking(res.data)
      await fetchExtra(res.data)
    } catch (err) {
      toast.error('Failed to load booking')
    } finally {
      setLoading(false)
    }
  }

  const fetchExtra = async (b) => {
    try {
      if (b.booking_type === 'FLIGHT' && b.flight_booking) {
        const r = await flightsAPI.getDetail(b.flight_booking.flight)
        setExtra(r.data)
      } else if (b.booking_type === 'HOTEL' && b.hotel_booking) {
        const r = await hotelsAPI.getDetail(b.hotel_booking.hotel)
        setExtra(r.data)
      } else if (b.booking_type === 'TRAIN' && b.train_booking) {
        const r = await trainsAPI.getDetail(b.train_booking.train)
        setExtra(r.data)
      } else if (b.booking_type === 'BUS' && b.bus_booking) {
        const r = await busesAPI.getDetail(b.bus_booking.bus)
        setExtra(r.data)
      } else if (b.booking_type === 'HOLIDAY' && b.holiday_booking) {
        const r = await holidaysAPI.getPackageDetail(b.holiday_booking.package)
        setExtra(r.data)
      }
    } catch {
      // Non-fatal — booking still renders without the extra detail.
    }
  }

  useEffect(() => { fetchBooking() }, [id])
  useEffect(() => {
    authAPI.getWallet().then(r => setWalletBalance(parseFloat(r.data.balance || 0))).catch(() => {})
  }, [])

  const handleAddFunds = async (e) => {
    e.preventDefault()
    const amt = parseFloat(topupAmount)
    if (!amt || amt <= 0) { toast.error('Enter a valid amount'); return }
    setAddingFunds(true)
    try {
      const res = await authAPI.addWalletFunds(amt)
      setWalletBalance(parseFloat(res.data.balance))
      toast.success(`₹${amt.toLocaleString('en-IN')} added to wallet!`)
      setTopupAmount('')
      setShowTopup(false)
    } catch { toast.error('Failed to add funds') }
    finally { setAddingFunds(false) }
  }

  const handleCancel = async () => {
    if (!window.confirm('Are you sure you want to cancel this booking?')) return
    setCancelling(true)
    try {
      await bookingsAPI.cancel(booking.booking_id || booking.id)
      toast.success('Booking cancelled')
      fetchBooking()
    } catch (err) {
      toast.error(err.response?.data?.error || 'Cancellation failed')
    } finally {
      setCancelling(false)
    }
  }

  const handlePay = async (e) => {
    e.preventDefault()
    // Validate card number
    if (method === 'CARD') {
      const digits = payForm.card_number.replace(/\D/g, '')
      if (digits.length !== 16) {
        toast.error('Card number must be exactly 16 digits')
        return
      }
    }
    setPaying(true)
    try {
      const payload = {
        booking_id: booking.booking_id || booking.id,
        payment_method: method,
      }
      if (method === 'CARD') {
        Object.assign(payload, {
          card_number: payForm.card_number,
          card_expiry: payForm.card_expiry,
          card_cvv: payForm.card_cvv,
          card_name: payForm.card_name,
        })
      } else if (method === 'UPI') {
        payload.upi_id = payForm.upi_id
      } else if (method === 'NET_BANKING') {
        payload.bank = payForm.bank
      }

      await paymentsAPI.initiate(payload)
      toast.success('Payment successful! Booking confirmed.')
      authAPI.getWallet().then(r => setWalletBalance(parseFloat(r.data.balance || 0))).catch(() => {})
      fetchBooking()
    } catch (err) {
      const data = err.response?.data
      const msg = data?.error || (typeof data === 'object' ? Object.values(data)[0] : null) || 'Payment failed'
      toast.error(Array.isArray(msg) ? msg[0] : msg)
    } finally {
      setPaying(false)
    }
  }

  if (loading) return <div className="loading-container"><div className="spinner" /><p>Loading booking...</p></div>
  if (!booking) return <div className="empty-state card" style={{ margin: '3rem auto', maxWidth: 480 }}><h3>Booking not found</h3><Link to="/my-bookings" className="btn btn-primary" style={{ marginTop: '1rem' }}>Back to My Bookings</Link></div>

  const typeLabel = booking.booking_type?.charAt(0) + (booking.booking_type?.slice(1) || '').toLowerCase()

  return (
    <div className="bookings-page">
      <div className="container" style={{ padding: '1.5rem' }}>
        <button className="btn btn-ghost" onClick={() => navigate('/my-bookings')} style={{ marginBottom: '1rem' }}>
          <FiArrowLeft /> Back to My Bookings
        </button>

        <div className="booking-detail-layout">
          {/* Left: details */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
            <div className="card booking-card">
              <div className="booking-card-header">
                <div className="booking-type">
                  <div className="booking-type-icon">{TYPE_ICONS[booking.booking_type] || <FiHash />}</div>
                  <div>
                    <h3 className="booking-title">{typeLabel} Booking</h3>
                    <p className="booking-id">#{booking.booking_id || booking.id}</p>
                  </div>
                </div>
                <span className={`badge ${STATUS_BADGES[booking.status] || 'badge-primary'}`}>{booking.status}</span>
              </div>

              <div className="divider" />

              <div className="booking-details">
                <div className="booking-detail-item">
                  <FiCalendar size={14} />
                  <span>Booked on: {formatDate(booking.created_at)}</span>
                </div>
              </div>

              {/* Type-specific info */}
              {booking.booking_type === 'FLIGHT' && booking.flight_booking && (
                <div className="type-info">
                  {extra && (
                    <p><MdFlight /> {extra.airline?.name} · {extra.flight_number} · {extra.origin?.city} ({extra.origin?.code}) → {extra.destination?.city} ({extra.destination?.code})</p>
                  )}
                  <p>Cabin: {booking.flight_booking.cabin_class}</p>
                  <p><FiUsers size={13} /> {booking.flight_booking.passengers?.length || 0} passenger(s)</p>
                  {booking.flight_booking.pnr_number && <p>PNR: {booking.flight_booking.pnr_number}</p>}
                </div>
              )}

              {booking.booking_type === 'HOTEL' && booking.hotel_booking && (
                <div className="type-info">
                  {extra && <p><MdHotel /> {extra.name} — <FiMapPin size={13} /> {extra.city}, {extra.state}</p>}
                  <p>Check-in: {formatDate(booking.hotel_booking.check_in)} → Check-out: {formatDate(booking.hotel_booking.check_out)}</p>
                  <p>{booking.hotel_booking.nights} night(s) · {booking.hotel_booking.rooms} room(s) · {booking.hotel_booking.guests} guest(s)</p>
                  {booking.hotel_booking.confirmation_number && <p>Confirmation #: {booking.hotel_booking.confirmation_number}</p>}
                </div>
              )}

              {booking.booking_type === 'TRAIN' && booking.train_booking && (
                <div className="type-info">
                  {extra && <p><MdTrain /> {extra.name} (#{extra.train_number}) · {extra.origin?.city} → {extra.destination?.city}</p>}
                  <p>Journey Date: {formatDate(booking.train_booking.journey_date)}</p>
                  <p><FiUsers size={13} /> {booking.train_booking.passengers?.length || 0} passenger(s)</p>
                  {booking.train_booking.pnr_number && <p>PNR: {booking.train_booking.pnr_number}</p>}
                </div>
              )}

              {booking.booking_type === 'BUS' && booking.bus_booking && (
                <div className="type-info">
                  {extra && <p><MdDirectionsBus /> {extra.operator?.name} · {extra.origin_city} → {extra.destination_city}</p>}
                  <p>Journey Date: {formatDate(booking.bus_booking.journey_date)}</p>
                  <p>Boarding: {booking.bus_booking.boarding_point} · Dropping: {booking.bus_booking.dropping_point}</p>
                  <p>Seats: {(booking.bus_booking.seat_numbers || []).join(', ')}</p>
                  {booking.bus_booking.ticket_number && <p>Ticket #: {booking.bus_booking.ticket_number}</p>}
                </div>
              )}

              {booking.booking_type === 'HOLIDAY' && booking.holiday_booking && (
                <div className="type-info">
                  {extra && <p><BsSun /> {extra.title} — <FiMapPin size={13} /> {extra.destination}</p>}
                  <p>{booking.holiday_booking.num_adults} adult(s), {booking.holiday_booking.num_children} child(ren)</p>
                </div>
              )}
            </div>

            {/* Price breakdown */}
            <div className="card">
              <h3 style={{ marginBottom: '1rem' }}>Price Breakdown</h3>
              <div className="price-row"><span>Base Amount</span><span>₹{Number(booking.total_amount).toLocaleString('en-IN')}</span></div>
              {Number(booking.tax_amount) > 0 && (
                <>
                  <div className="price-row" style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                    <span style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                      Taxes &amp; Fees
                      <span style={{
                        fontSize: '0.72rem',
                        background: 'rgba(99,102,241,0.15)',
                        color: '#818cf8',
                        padding: '1px 7px',
                        borderRadius: 20,
                      }}>
                        {booking.booking_type === 'FLIGHT' ? 'GST 18%'
                          : booking.booking_type === 'HOTEL' ? 'GST 12%'
                          : booking.booking_type === 'TRAIN' ? 'GST 5%'
                          : booking.booking_type === 'BUS'   ? 'GST 5%'
                          : 'GST 5%'}
                      </span>
                    </span>
                    <span>₹{Number(booking.tax_amount).toLocaleString('en-IN')}</span>
                  </div>
                  <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', paddingLeft: '0.25rem', paddingBottom: '0.5rem' }}>
                    {booking.booking_type === 'FLIGHT'
                      ? '18% GST applicable on air travel as per Indian tax laws'
                      : booking.booking_type === 'HOTEL'
                      ? '12% GST applicable on hotel accommodation'
                      : '5% GST applicable on surface transport'}
                  </div>
                </>
              )}
              {Number(booking.discount_amount) > 0 && (
                <div className="price-row" style={{ color: 'var(--success)' }}>
                  <span>Discount {booking.promo_code && `(${booking.promo_code})`}</span>
                  <span>−₹{Number(booking.discount_amount).toLocaleString('en-IN')}</span>
                </div>
              )}
              <div className="divider" />
              <div className="price-row" style={{ fontWeight: 700, fontSize: '1.1rem' }}>
                <span>Total</span>
                <span className="price-highlight">₹{Number(booking.final_amount).toLocaleString('en-IN')}</span>
              </div>
              {Number(booking.refund_amount) > 0 && (
                <div className="price-row" style={{ color: 'var(--success)' }}><span>Refunded</span><span>₹{Number(booking.refund_amount).toLocaleString('en-IN')}</span></div>
              )}
            </div>

            {(booking.status === 'CONFIRMED' || booking.status === 'PENDING') && (
              <button className="btn btn-danger" style={{ alignSelf: 'flex-start' }} onClick={handleCancel} disabled={cancelling}>
                <FiX /> {cancelling ? 'Cancelling...' : 'Cancel Booking'}
              </button>
            )}
          </div>

          {/* Right: payment panel */}
          <div className="glass payment-panel">
            {booking.status === 'CONFIRMED' && (
              <div className="payment-success">
                <FiCheckCircle size={40} style={{ color: 'var(--success)' }} />
                <h3>Booking Confirmed</h3>
                <p>Your payment was successful and this booking is confirmed.</p>
              </div>
            )}

            {booking.status === 'CANCELLED' && (
              <div className="payment-success">
                <FiX size={40} style={{ color: 'var(--danger)' }} />
                <h3>Booking Cancelled</h3>
                {booking.cancellation_reason && <p>{booking.cancellation_reason}</p>}
              </div>
            )}

            {booking.status === 'PENDING' && (
              <>
                <h3><FiCreditCard /> Complete Payment</h3>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginBottom: '1rem' }}>
                  Amount due: <strong className="price-highlight">₹{Number(booking.final_amount).toLocaleString('en-IN')}</strong>
                </p>

                <div className="tab-nav" style={{ marginBottom: '1rem' }}>
                  {PAYMENT_METHODS.map(m => (
                    <button
                      key={m.value}
                      type="button"
                      className={`tab-btn ${method === m.value ? 'active' : ''}`}
                      onClick={() => setMethod(m.value)}
                      style={{ fontSize: '0.75rem', padding: '0.5rem' }}
                    >
                      {m.label}
                    </button>
                  ))}
                </div>

                <form onSubmit={handlePay} className="panel-form">
                  {method === 'CARD' && (
                    <>
                      <div className="form-group">
                        <label className="form-label">Name on Card</label>
                        <input className="form-input" required value={payForm.card_name}
                          onChange={e => setPayForm(p => ({ ...p, card_name: e.target.value }))} />
                      </div>
                      <div className="form-group">
                        <label className="form-label">Card Number</label>
                        <input className="form-input" required
                          placeholder="1234 5678 9012 3456"
                          value={payForm.card_number}
                          onChange={handleCardNumber}
                          maxLength={19}
                          inputMode="numeric"
                          style={{ letterSpacing: '0.1rem' }}
                        />
                        {cardError && <p style={{ color: '#ef4444', fontSize: '0.75rem', marginTop: '0.25rem' }}>{cardError}</p>}
                      </div>
                      <div style={{ display: 'flex', gap: '0.75rem' }}>
                        <div className="form-group" style={{ flex: 1 }}>
                          <label className="form-label">Expiry (MM/YY)</label>
                          <input className="form-input" required placeholder="12/28" value={payForm.card_expiry}
                            onChange={e => setPayForm(p => ({ ...p, card_expiry: e.target.value }))} />
                        </div>
                        <div className="form-group" style={{ flex: 1 }}>
                          <label className="form-label">CVV</label>
                          <input className="form-input" required placeholder="123"
                            value={payForm.card_cvv}
                            onChange={e => setPayForm(p => ({ ...p, card_cvv: e.target.value.replace(/\D/g,'').slice(0,3) }))}
                            maxLength={3} inputMode="numeric"
                          />
                        </div>
                      </div>
                    </>
                  )}

                  {method === 'UPI' && (
                    <div className="form-group">
                      <label className="form-label">UPI ID</label>
                      <input className="form-input" required placeholder="name@bank" value={payForm.upi_id}
                        onChange={e => setPayForm(p => ({ ...p, upi_id: e.target.value }))} />
                    </div>
                  )}

                  {method === 'NET_BANKING' && (
                    <div className="form-group">
                      <label className="form-label">Select Bank</label>
                      <select className="form-input" required value={payForm.bank}
                        onChange={e => setPayForm(p => ({ ...p, bank: e.target.value }))}>
                        <option value="">Choose your bank</option>
                        {BANKS.map(b => <option key={b} value={b}>{b}</option>)}
                      </select>
                    </div>
                  )}

                  {method === 'WALLET' && (
                    <div>
                      {/* Balance display */}
                      <div style={{
                        background: 'rgba(99,102,241,0.1)',
                        border: '1px solid rgba(99,102,241,0.25)',
                        borderRadius: '10px',
                        padding: '1rem',
                        marginBottom: '0.75rem',
                      }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <MdAccountBalanceWallet size={20} style={{ color: '#818cf8' }} />
                            <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Wallet Balance</span>
                          </div>
                          <span style={{ fontWeight: 700, fontSize: '1.1rem', color: walletBalance >= Number(booking.final_amount) ? '#10b981' : '#ef4444' }}>
                            ₹{walletBalance !== null ? walletBalance.toLocaleString('en-IN') : '...'}
                          </span>
                        </div>

                        {/* Insufficient balance warning */}
                        {walletBalance !== null && walletBalance < Number(booking.final_amount) && (
                          <div style={{ marginTop: '0.6rem', padding: '0.5rem 0.75rem', background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.3)', borderRadius: '8px', fontSize: '0.8rem', color: '#ef4444' }}>
                            ⚠ Insufficient balance. Need ₹{(Number(booking.final_amount) - walletBalance).toLocaleString('en-IN')} more.
                          </div>
                        )}

                        {/* Sufficient balance confirmation */}
                        {walletBalance !== null && walletBalance >= Number(booking.final_amount) && (
                          <div style={{ marginTop: '0.6rem', fontSize: '0.8rem', color: '#10b981' }}>
                            ✓ Balance sufficient — ₹{(walletBalance - Number(booking.final_amount)).toLocaleString('en-IN')} will remain after payment.
                          </div>
                        )}
                      </div>

                      {/* Add Balance section */}
                      {walletBalance !== null && walletBalance < Number(booking.final_amount) && (
                        <div>
                          {!showTopup ? (
                            <button type="button" className="btn btn-outline w-full"
                              onClick={() => setShowTopup(true)}
                              style={{ marginBottom: '0.75rem', borderColor: '#818cf8', color: '#818cf8' }}>
                              <FiPlusCircle size={14} /> Add Money to Wallet
                            </button>
                          ) : (
                            <div style={{ background: 'rgba(99,102,241,0.08)', border: '1px solid rgba(99,102,241,0.2)', borderRadius: '10px', padding: '1rem', marginBottom: '0.75rem' }}>
                              <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>Add funds to your wallet</p>
                              <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '0.5rem' }}>
                                {[500, 1000, 2000, 5000].map(amt => (
                                  <button key={amt} type="button"
                                    className={`btn btn-sm ${topupAmount == amt ? 'btn-primary' : 'btn-outline'}`}
                                    style={{ fontSize: '0.75rem', padding: '0.3rem 0.6rem' }}
                                    onClick={() => setTopupAmount(String(amt))}>
                                    ₹{amt.toLocaleString('en-IN')}
                                  </button>
                                ))}
                              </div>
                              <div style={{ display: 'flex', gap: '0.5rem' }}>
                                <input
                                  type="number" min="1" placeholder="Custom amount"
                                  className="form-input"
                                  value={topupAmount}
                                  onChange={e => setTopupAmount(e.target.value)}
                                  style={{ flex: 1 }}
                                />
                                <button type="button" className="btn btn-primary"
                                  onClick={handleAddFunds} disabled={addingFunds}>
                                  {addingFunds ? '...' : 'Add'}
                                </button>
                                <button type="button" className="btn btn-ghost"
                                  onClick={() => { setShowTopup(false); setTopupAmount('') }}>
                                  ✕
                                </button>
                              </div>
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  )}

                  {method === 'EMI' && null}

                  <button type="submit" className="btn btn-primary w-full"
                    disabled={paying || (method === 'WALLET' && walletBalance !== null && walletBalance < Number(booking.final_amount))}
                    style={{ marginTop: '0.5rem' }}>
                    {paying ? 'Processing...' : `Pay ₹${Number(booking.final_amount).toLocaleString('en-IN')}`}
                  </button>
                </form>
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
