import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { itineraryAPI } from '../api'
import { getActivitiesForCity } from '../data/cityActivities'
import toast from 'react-hot-toast'
import {
  FiMapPin, FiCalendar, FiClock, FiDollarSign,
  FiArrowLeft, FiGlobe, FiLock, FiActivity,
  FiCamera, FiCoffee, FiZap, FiSun, FiList,
} from 'react-icons/fi'
import './ItineraryDetail.css'

const TYPE_META = {
  SIGHTSEEING: { label: 'Sightseeing', icon: <FiCamera />,  color: '#818cf8' },
  FOOD:        { label: 'Food & Drink', icon: <FiCoffee />, color: '#fb923c' },
  ADVENTURE:   { label: 'Adventure',   icon: <FiZap />,    color: '#34d399' },
  RELAXATION:  { label: 'Relaxation',  icon: <FiSun />,    color: '#f472b6' },
  OTHER:       { label: 'Other',       icon: <FiList />,   color: '#94a3b8' },
}

export default function ItineraryDetail() {
  const { id } = useParams()
  const [trip, setTrip]     = useState(null)
  const [loading, setLoading] = useState(true)
  const [activeStop, setActiveStop] = useState(0)

  useEffect(() => {
    itineraryAPI.getTrip(id)
      .then(r => setTrip(r.data))
      .catch(() => toast.error('Could not load trip'))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) {
    return (
      <div className="id-loading">
        <span className="id-spinner" /> Loading trip...
      </div>
    )
  }

  if (!trip) {
    return (
      <div className="id-loading">
        Trip not found.{' '}
        <Link to="/itinerary" className="id-back-link">Go back</Link>
      </div>
    )
  }

  const stops = trip.stops || []

  // Merge saved activities + city suggestions
  const enrichedStops = stops.map(stop => {
    const suggestions = getActivitiesForCity(stop.city)
    // saved activities from DB
    const saved = (stop.activities || []).map(a => ({ ...a, _source: 'saved' }))
    // suggestions not already saved by name
    const savedNames = new Set(saved.map(a => a.name.toLowerCase()))
    const extra = suggestions
      .filter(s => !savedNames.has(s.name.toLowerCase()))
      .map(s => ({ ...s, _source: 'suggestion', id: `sug_${s.name}` }))
    return { ...stop, allActivities: [...saved, ...extra] }
  })

  const totalCost = stops
    .flatMap(s => s.activities || [])
    .reduce((sum, a) => sum + parseFloat(a.estimated_cost || 0), 0)

  const days = Math.round(
    (new Date(trip.end_date) - new Date(trip.start_date)) / 86400000
  ) + 1

  const currentStop = enrichedStops[activeStop]

  return (
    <div className="id-page">
      {/* ── Hero ── */}
      <div className="id-hero">
        <div className="id-hero-bg" />
        <div className="container id-hero-content">
          <Link to="/itinerary" className="id-back">
            <FiArrowLeft /> All Trips
          </Link>
          <div className="id-hero-body">
            <div>
              <h1 className="id-trip-title">{trip.name}</h1>
              <div className="id-trip-meta">
                <span><FiCalendar /> {trip.start_date} → {trip.end_date}</span>
                <span className="id-days-badge">{days} days</span>
                <span className="id-vis-badge">
                  {trip.is_public ? <><FiGlobe /> Public</> : <><FiLock /> Private</>}
                </span>
              </div>
              {trip.description && <p className="id-trip-desc">{trip.description}</p>}
            </div>
            <div className="id-stat-row">
              <div className="id-stat">
                <span className="id-stat-label">Stops</span>
                <span className="id-stat-val">{stops.length}</span>
              </div>
              <div className="id-stat">
                <span className="id-stat-label">Activities</span>
                <span className="id-stat-val">
                  {stops.reduce((s, st) => s + (st.activities?.length ?? 0), 0)}
                </span>
              </div>
              <div className="id-stat">
                <span className="id-stat-label">Budget</span>
                <span className="id-stat-val" style={{ fontSize: '1rem' }}>
                  {totalCost > 0 ? '₹' + totalCost.toLocaleString('en-IN') : '—'}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* ── Body ── */}
      <div className="container id-body">
        {stops.length === 0 ? (
          <div className="id-empty card">
            <p>No stops in this trip.</p>
            <Link to="/itinerary" className="btn btn-outline btn-sm">
              <FiArrowLeft /> Back
            </Link>
          </div>
        ) : (
          <div className="id-layout">
            {/* Left: Stop selector */}
            <div className="id-sidebar">
              <h3 className="id-sidebar-title">Destinations</h3>
              {enrichedStops.map((stop, si) => (
                <button
                  key={stop.id}
                  className={'id-stop-tab' + (activeStop === si ? ' active' : '')}
                  onClick={() => setActiveStop(si)}
                >
                  <div className="id-stop-tab-dot">{si + 1}</div>
                  <div className="id-stop-tab-info">
                    <span className="id-stop-tab-city">{stop.city}</span>
                    {stop.country && (
                      <span className="id-stop-tab-country">{stop.country}</span>
                    )}
                    <span className="id-stop-tab-dates">
                      {stop.arrival_date} → {stop.departure_date}
                    </span>
                  </div>
                  <span className="id-stop-tab-count">
                    {stop.allActivities.length}
                  </span>
                </button>
              ))}

              {/* Budget summary */}
              {totalCost > 0 && (
                <div className="id-budget-box">
                  <h4><FiDollarSign /> Budget</h4>
                  <div className="id-budget-item">
                    <span>Activity cost</span>
                    <strong>₹{totalCost.toLocaleString('en-IN')}</strong>
                  </div>
                  {trip.budget && (
                    <>
                      <div className="id-budget-item">
                        <span>Trip budget</span>
                        <strong>₹{Number(trip.budget.total_budget).toLocaleString('en-IN')}</strong>
                      </div>
                      <div className="id-budget-item">
                        <span>Spent</span>
                        <strong>₹{Number(trip.budget.spent).toLocaleString('en-IN')}</strong>
                      </div>
                    </>
                  )}
                </div>
              )}
            </div>

            {/* Right: Activities for active stop */}
            {currentStop && (
              <div className="id-main">
                {/* Stop header */}
                <div className="id-main-header">
                  <div>
                    <h2 className="id-main-city">
                      <FiMapPin /> {currentStop.city}
                      {currentStop.country && (
                        <span className="id-main-country">, {currentStop.country}</span>
                      )}
                    </h2>
                    <p className="id-main-dates">
                      <FiCalendar /> {currentStop.arrival_date} → {currentStop.departure_date}
                    </p>
                  </div>
                  <div className="id-main-badges">
                    <span className="id-act-badge">
                      {(currentStop.activities || []).length} planned
                    </span>
                    <span className="id-sug-badge">
                      +{currentStop.allActivities.filter(a => a._source === 'suggestion').length} suggestions
                    </span>
                  </div>
                </div>

                {/* Saved activities */}
                {(currentStop.activities || []).length > 0 && (
                  <div className="id-section">
                    <h3 className="id-section-label">Your Planned Activities</h3>
                    <div className="id-activity-grid">
                      {currentStop.activities.map(act => {
                        const meta = TYPE_META[act.activity_type] || TYPE_META.OTHER
                        const cityActs = getActivitiesForCity(currentStop.city)
                        const match = cityActs.find(c => c.name.toLowerCase() === act.name.toLowerCase())
                        return (
                          <div key={act.id} className="id-act-card saved">
                            <div className="id-act-card-img">
                              {match?.img
                                ? <img src={match.img} alt={act.name} loading="lazy" />
                                : <div className="id-act-card-img-placeholder" style={{ background: meta.color + '22' }}>
                                    <span style={{ fontSize: '2.5rem' }}>{meta.icon}</span>
                                  </div>
                              }
                              <div className="id-act-card-type" style={{ background: meta.color }}>
                                {meta.icon} {meta.label}
                              </div>
                            </div>
                            <div className="id-act-card-body">
                              <h4>{act.name}</h4>
                              {match?.desc && <p className="id-act-card-desc">{match.desc}</p>}
                              <div className="id-act-card-meta">
                                {act.date && <span><FiCalendar /> {act.date}</span>}
                                {act.start_time && (
                                  <span><FiClock /> {act.start_time.slice(0, 5)}</span>
                                )}
                                {act.duration_hours && (
                                  <span><FiActivity /> {act.duration_hours}h</span>
                                )}
                              </div>
                              {act.description && (
                                <p className="id-act-card-note">{act.description}</p>
                              )}
                            </div>
                            <div className="id-act-card-cost">
                              ₹{Number(act.estimated_cost).toLocaleString('en-IN')}
                            </div>
                          </div>
                        )
                      })}
                    </div>
                  </div>
                )}

                {/* City suggestions */}
                {currentStop.allActivities.filter(a => a._source === 'suggestion').length > 0 && (
                  <div className="id-section">
                    <h3 className="id-section-label">
                      Suggested Activities in {currentStop.city}
                      <span className="id-section-sub"> — add these when planning your next trip</span>
                    </h3>
                    <div className="id-activity-grid">
                      {currentStop.allActivities
                        .filter(a => a._source === 'suggestion')
                        .map(act => {
                          const meta = TYPE_META[act.type] || TYPE_META.OTHER
                          return (
                            <div key={act.id} className="id-act-card suggestion">
                              <div className="id-act-card-img">
                                {act.img
                                  ? <img src={act.img} alt={act.name} loading="lazy" />
                                  : <div className="id-act-card-img-placeholder" style={{ background: meta.color + '22' }}>
                                      <span style={{ fontSize: '2.5rem' }}>{meta.icon}</span>
                                    </div>
                                }
                                <div className="id-act-card-type" style={{ background: meta.color }}>
                                  {meta.icon} {meta.label}
                                </div>
                                <div className="id-act-card-suggest-tag">Suggestion</div>
                              </div>
                              <div className="id-act-card-body">
                                <h4>{act.name}</h4>
                                <p className="id-act-card-desc">{act.desc}</p>
                                <div className="id-act-card-meta">
                                  <span><FiClock /> {act.time}</span>
                                  <span><FiActivity /> {act.duration}h</span>
                                </div>
                              </div>
                              <div className="id-act-card-cost">
                                ₹{Number(act.cost).toLocaleString('en-IN')}
                              </div>
                            </div>
                          )
                        })}
                    </div>
                  </div>
                )}

                {currentStop.allActivities.length === 0 && (
                  <div className="id-no-act-state">
                    <p>No activities found for {currentStop.city}.</p>
                    <Link to="/itinerary" className="btn btn-outline btn-sm">
                      Edit Trip
                    </Link>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        <div className="id-footer-actions">
          <Link to="/itinerary" className="btn btn-outline">
            <FiArrowLeft /> Back to Itineraries
          </Link>
        </div>
      </div>
    </div>
  )
}
