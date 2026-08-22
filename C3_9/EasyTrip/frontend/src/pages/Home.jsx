import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { flightsAPI, hotelsAPI, holidaysAPI, mlAPI } from '../api'
import { useAuth } from '../context/AuthContext'
import { MdFlight, MdHotel, MdTrain, MdDirectionsBus } from 'react-icons/md'
import { BsSun, BsArrowRight, BsShieldCheck, BsHeadset } from 'react-icons/bs'
import { FiMapPin, FiCalendar, FiUsers, FiArrowRight, FiTrendingUp } from 'react-icons/fi'
import './Home.css'

const DEST_IMAGES = {
  'Goa':        'https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=600&q=80',
  'Mumbai':     'https://images.unsplash.com/photo-1570168007204-dfb528c6958f?w=600&q=80',
  'Delhi':      'https://images.unsplash.com/photo-1587474260584-136574528ed5?w=600&q=80',
  'Jaipur':     'https://images.unsplash.com/photo-1599661046289-e31897846e41?w=600&q=80',
  'Manali':     'https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?w=600&q=80',
  'Kerala':     'https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=600&q=80',
  'Agra':       'https://images.unsplash.com/photo-1564507592333-c60657eea523?w=600&q=80',
  'Shimla':     'https://images.unsplash.com/photo-1597150730853-0b5c9d892db8?w=600&q=80',
  'Bangalore':  'https://images.unsplash.com/photo-1596176530529-78163a4f7af2?w=600&q=80',
  'Chennai':    'https://images.unsplash.com/photo-1582510003544-4d00b7f74220?w=600&q=80',
  'Hyderabad':  'https://images.unsplash.com/photo-1563639498-00b9e62a4b5b?w=600&q=80',
  'Kolkata':    'https://images.unsplash.com/photo-1558431382-27e303142255?w=600&q=80',
  'Varanasi':   'https://images.unsplash.com/photo-1561361058-c24cecae35ca?w=600&q=80',
  'Udaipur':    'https://images.unsplash.com/photo-1521217033559-db5dc3d2e3a9?w=600&q=80',
  'Darjeeling': 'https://images.unsplash.com/photo-1544233726-9f1d2b27be8b?w=600&q=80',
  'Rishikesh':  'https://images.unsplash.com/photo-1591018068904-83a3df4e2f94?w=600&q=80',
  'Ooty':       'https://images.unsplash.com/photo-1582553963048-4f04c7c3dd4e?w=600&q=80',
  'Amritsar':   'https://images.unsplash.com/photo-1558612893-3f5e4b500d65?w=600&q=80',
  'Leh':        'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80',
  'Kashmir':    'https://images.unsplash.com/photo-1605640840605-14ac1855827b?w=600&q=80',
}

const SERVICES = [
  { icon: <MdFlight size={28} />, label: 'Flights', desc: 'Search thousands of routes', to: '/flights', color: '#6366f1' },
  { icon: <MdHotel size={28} />, label: 'Hotels', desc: 'Best stays at any budget', to: '/hotels', color: '#06b6d4' },
  { icon: <MdTrain size={28} />, label: 'Trains', desc: 'Comfortable rail journeys', to: '/trains', color: '#10b981' },
  { icon: <MdDirectionsBus size={28} />, label: 'Buses', desc: 'Affordable bus travel', to: '/buses', color: '#f59e0b' },
  { icon: <BsSun size={28} />, label: 'Holidays', desc: 'All-inclusive packages', to: '/holidays', color: '#ef4444' },
]

const FEATURES = [
  { icon: <BsShieldCheck size={24} />, title: 'Secure Booking', desc: 'Your payments are fully encrypted and protected.' },
  { icon: <FiTrendingUp size={24} />, title: 'Best Price Guarantee', desc: 'We match or beat any price you find elsewhere.' },
  { icon: <BsHeadset size={24} />, title: '24/7 Support', desc: 'Our travel experts are available around the clock.' },
]

export default function Home() {
  const navigate = useNavigate()
  const { isAuthenticated } = useAuth()
  const [popularRoutes, setPopularRoutes] = useState([])
  const [popularDestinations, setPopularDestinations] = useState([])
  const [featuredPackages, setFeaturedPackages] = useState([])
  const [mlRecommendations, setMlRecommendations] = useState([])
  const [quickSearch, setQuickSearch] = useState({ from: '', to: '', date: '', passengers: 1 })

  useEffect(() => {
    flightsAPI.getPopularRoutes().then(r => setPopularRoutes((r.data.results || r.data || []).slice(0, 4))).catch(() => {})
    hotelsAPI.getPopularDestinations().then(r => setPopularDestinations((r.data.results || r.data || []).slice(0, 6))).catch(() => {})
    holidaysAPI.getFeatured().then(r => setFeaturedPackages((r.data.results || r.data || []).slice(0, 6))).catch(() => {})
  }, [])

  useEffect(() => {
    if (isAuthenticated) {
      mlAPI.getRecommendations().then(r => setMlRecommendations((r.data.results || r.data || []).slice(0, 4))).catch(() => {})
    }
  }, [isAuthenticated])

  const handleFlightSearch = (e) => {
    e.preventDefault()
    const params = new URLSearchParams()
    if (quickSearch.from) params.set('origin', quickSearch.from)
    if (quickSearch.to) params.set('destination', quickSearch.to)
    if (quickSearch.date) params.set('date', quickSearch.date)
    if (quickSearch.passengers) params.set('passengers', quickSearch.passengers)
    navigate(`/flights?${params.toString()}`)
  }

  return (
    <div className="home">
      {/* Hero */}
      <section className="hero">
        <div className="hero__bg-orb hero__bg-orb--1" />
        <div className="hero__bg-orb hero__bg-orb--2" />
        <div className="hero__bg-orb hero__bg-orb--3" />

        <div className="container hero__content">
          <div className="hero__text animate-fadeInUp">
            <div className="badge badge-primary hero__badge">
              ✈ Your journey begins here
            </div>
            <h1 className="hero__title">
              Explore the World<br />
              <span className="grad-text">Without Limits</span>
            </h1>
            <p className="hero__subtitle">
              Book flights, hotels, trains, buses and holiday packages — all in one place. 
              Get the best deals and travel smarter.
            </p>
          </div>

          {/* Quick Search */}
          <div className="search-card glass animate-fadeInUp">
            {/* Service Tabs */}
            <div className="search-tabs">
              {SERVICES.map(s => (
                <Link key={s.to} to={s.to} className="search-tab-link">
                  {s.icon} {s.label}
                </Link>
              ))}
            </div>

            {/* Flight Search Form */}
            <form className="search-form" onSubmit={handleFlightSearch}>
              <div className="search-form__fields">
                <div className="search-field">
                  <FiMapPin className="search-icon" />
                  <input
                    className="search-input"
                    placeholder="From (city/airport code)"
                    value={quickSearch.from}
                    onChange={e => setQuickSearch(p => ({ ...p, from: e.target.value }))}
                  />
                </div>
                <div className="search-field">
                  <FiMapPin className="search-icon" />
                  <input
                    className="search-input"
                    placeholder="To (city/airport code)"
                    value={quickSearch.to}
                    onChange={e => setQuickSearch(p => ({ ...p, to: e.target.value }))}
                  />
                </div>
                <div className="search-field">
                  <FiCalendar className="search-icon" />
                  <input
                    className="search-input"
                    type="date"
                    value={quickSearch.date}
                    onChange={e => setQuickSearch(p => ({ ...p, date: e.target.value }))}
                    min={new Date().toISOString().split('T')[0]}
                  />
                </div>
                <div className="search-field">
                  <FiUsers className="search-icon" />
                  <input
                    className="search-input"
                    type="number"
                    min="1"
                    max="9"
                    placeholder="Passengers"
                    value={quickSearch.passengers}
                    onChange={e => setQuickSearch(p => ({ ...p, passengers: e.target.value }))}
                  />
                </div>
                <button type="submit" className="btn btn-primary search-btn">
                  Search Flights <FiArrowRight />
                </button>
              </div>
            </form>
          </div>
        </div>

        {/* Floating stats */}
        <div className="hero__stats container">
          {[
            { value: '500+', label: 'Airlines' },
            { value: '10K+', label: 'Hotels' },
            { value: '50K+', label: 'Happy Travelers' },
            { value: '150+', label: 'Destinations' },
          ].map((s, i) => (
            <div key={i} className="stat-card glass">
              <div className="stat-value">{s.value}</div>
              <div className="stat-label">{s.label}</div>
            </div>
          ))}
        </div>
      </section>

      {/* Services Grid */}
      <section className="section services-section">
        <div className="container">
          <div className="section-header">
            <h2>Everything You Need to Travel</h2>
            <p>One platform for all your travel needs</p>
          </div>
          <div className="services-grid">
            {SERVICES.map(service => (
              <Link key={service.to} to={service.to} className="service-card card">
                <div className="service-icon" style={{ '--service-color': service.color }}>
                  {service.icon}
                </div>
                <h3>{service.label}</h3>
                <p>{service.desc}</p>
                <span className="service-arrow"><BsArrowRight /></span>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Popular Destinations */}
      {popularDestinations.length > 0 && (
        <section className="section destinations-section">
          <div className="container">
            <div className="section-header">
              <h2>Popular Destinations</h2>
              <p>Discover top-rated hotels in trending cities</p>
            </div>
            <div className="destinations-grid">
              {popularDestinations.map((dest, i) => {
                const cityName = dest.city || dest
                const imgUrl = DEST_IMAGES[cityName] || `https://source.unsplash.com/600x400/?${encodeURIComponent(cityName)},india`
                return (
                  <Link
                    key={i}
                    to={`/hotels?city=${cityName}`}
                    className="dest-card"
                    style={{ backgroundImage: `url(${imgUrl})`, backgroundSize: 'cover', backgroundPosition: 'center' }}
                  >
                    <div className="dest-overlay" />
                    <div className="dest-content">
                      <FiMapPin />
                      <h3>{cityName}</h3>
                      {dest.hotels && <p>{dest.hotels} Hotels</p>}
                    </div>
                  </Link>
                )
              })}
            </div>
          </div>
        </section>
      )}

      {/* Featured Packages */}
      {featuredPackages.length > 0 && (
        <section className="section packages-section">
          <div className="container">
            <div className="section-header">
              <h2>Featured Holiday Packages</h2>
              <p>Curated experiences for unforgettable memories</p>
              <Link to="/holidays" className="btn btn-outline btn-sm section-cta">
                View All Packages <BsArrowRight />
              </Link>
            </div>
            <div className="packages-grid">
              {featuredPackages.map(pkg => (
                <Link key={pkg.id} to={`/holidays/${pkg.id}`} className="package-card card">
                  <div className="package-info">
                    <div className="badge badge-primary">{pkg.category_name || 'Featured'}</div>
                    <h3>{pkg.title}</h3>
                    <p>{pkg.destination}</p>
                    <div className="package-meta">
                      <span>{pkg.duration_days} Days</span>
                      <span>·</span>
                      <span>{pkg.max_persons} Persons</span>
                    </div>
                    <div className="package-price">
                      <span className="from-label">From</span>
                      <span className="price price-highlight">₹{Number(pkg.price_per_person).toLocaleString('en-IN')}</span>
                      <span className="per-person">/ person</span>
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* ML Recommendations — shown only when logged in */}
      {mlRecommendations.length > 0 && (
        <section className="section packages-section" style={{ background: 'linear-gradient(135deg, #0f172a, #1e1b4b)' }}>
          <div className="container">
            <div className="section-header">
              <h2 style={{ color: '#fff' }}>✨ Recommended For You</h2>
              <p style={{ color: 'rgba(255,255,255,0.6)' }}>Personalised picks based on your travel preferences</p>
              <Link to="/holidays" className="btn btn-outline btn-sm section-cta">View All <BsArrowRight /></Link>
            </div>
            <div className="packages-grid">
              {mlRecommendations.map(pkg => (
                <Link key={pkg.id} to={`/holidays/${pkg.id}`} className="package-card card">
                  <div className="package-info">
                    <div className="badge badge-warning">{pkg.category_name || 'Recommended'}</div>
                    <h3>{pkg.title}</h3>
                    <p>{pkg.destination}</p>
                    <div className="package-meta">
                      <span>{pkg.duration_days} Days</span>
                      <span>·</span>
                      <span>Max {pkg.max_persons} persons</span>
                    </div>
                    <div className="package-price">
                      <span className="from-label">From</span>
                      <span className="price price-highlight">₹{Number(pkg.price_per_person).toLocaleString('en-IN')}</span>
                      <span className="per-person">/ person</span>
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* Why Us */}
      <section className="section why-section">
        <div className="container">
          <div className="section-header">
            <h2>Why Choose EasyTrip?</h2>
            <p>We make travel planning simple and stress-free</p>
          </div>
          <div className="features-grid">
            {FEATURES.map((f, i) => (
              <div key={i} className="feature-card card">
                <div className="feature-icon">{f.icon}</div>
                <h3>{f.title}</h3>
                <p>{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Banner */}
      <section className="cta-section">
        <div className="container cta-inner">
          <div>
            <h2>Ready to Start Your Journey?</h2>
            <p>Join thousands of happy travelers using EasyTrip every day</p>
          </div>
          <div className="cta-buttons">
            <Link to="/register" className="btn btn-primary">Get Started Free</Link>
            <Link to="/flights" className="btn btn-outline">Search Flights</Link>
          </div>
        </div>
      </section>
    </div>
  )
}
