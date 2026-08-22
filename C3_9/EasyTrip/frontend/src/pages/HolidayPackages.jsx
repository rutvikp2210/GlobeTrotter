import { useState, useEffect, useRef } from 'react'
import { Link } from 'react-router-dom'
import { holidaysAPI, mlAPI } from '../api'
import { BsSun } from 'react-icons/bs'
import { FiMapPin, FiCalendar, FiUsers, FiArrowRight, FiSearch, FiZap } from 'react-icons/fi'
import toast from 'react-hot-toast'
import './HolidayPackages.css'

const CATEGORY_IMAGES = {
  'Beach':     'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&q=80',
  'Mountains': 'https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=600&q=80',
  'Temple':    'https://images.unsplash.com/photo-1561361058-c24cecae35ca?w=600&q=80',
  'Hills':     'https://images.unsplash.com/photo-1544233726-9f1d2b27be8b?w=600&q=80',
  'Adventure': 'https://images.unsplash.com/photo-1551632811-561732d1e306?w=600&q=80',
  'Honeymoon': 'https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=600&q=80',
  'Wildlife':  'https://images.unsplash.com/photo-1547471080-7cc2caa01a7e?w=600&q=80',
}

const DEST_IMAGES = {
  // Beach
  'Goa':          'https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=600&q=80',
  'Andaman':      'https://images.unsplash.com/photo-1559628376-f3fe5f782a2e?w=600&q=80',
  'Maldives':     'https://images.unsplash.com/photo-1514282401047-d79a71a590e8?w=600&q=80',
  'Lakshadweep':  'https://images.unsplash.com/photo-1573843981267-be1999ff37cd?w=600&q=80',
  'Puri':         'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&q=80',

  // Mountains
  'Manali':       'https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?w=600&q=80',
  'Leh Ladakh':   'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80',
  'Kashmir':      'https://images.unsplash.com/photo-1605640840605-14ac1855827b?w=600&q=80',
  'Spiti Valley': 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=600&q=80',
  'Kedarnath':    'https://images.unsplash.com/photo-1585516486619-adaa4efbcf37?w=600&q=80',
  'Uttarakhand':  'https://images.unsplash.com/photo-1588083949404-c4f1ed1323b3?w=600&q=80',
  'Auli':         'https://images.unsplash.com/photo-1609340013920-4e49e5a5b27a?w=600&q=80',

  // Hills
  'Shimla':       'https://images.unsplash.com/photo-1597150730853-0b5c9d892db8?w=600&q=80',
  'Mussoorie':    'https://images.unsplash.com/photo-1629280483731-a87dac7c8f9f?w=600&q=80',
  'Ooty':         'https://images.unsplash.com/photo-1582553963048-4f04c7c3dd4e?w=600&q=80',
  'Darjeeling':   'https://images.unsplash.com/photo-1544233726-9f1d2b27be8b?w=600&q=80',
  'Coorg':        'https://images.unsplash.com/photo-1592134403011-8e9aabcdea2e?w=600&q=80',

  // Adventure
  'Rishikesh':    'https://images.unsplash.com/photo-1591018068904-83a3df4e2f94?w=600&q=80',
  'Chopta':       'https://images.unsplash.com/photo-1588083949404-c4f1ed1323b3?w=600&q=80',
  'Meghalaya':    'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80',

  // Temple / Spiritual
  'Varanasi':     'https://images.unsplash.com/photo-1561361058-c24cecae35ca?w=600&q=80',
  'Tirupati':     'https://images.unsplash.com/photo-1588244975685-0813ef79b2db?w=600&q=80',
  'Amritsar':     'https://images.unsplash.com/photo-1609534058-d8b6cc36b68f?w=600&q=80',
  'Mathura':      'https://images.unsplash.com/photo-1564507592333-c60657eea523?w=600&q=80',
  'Hampi':        'https://images.unsplash.com/photo-1558431382-27e303142255?w=600&q=80',

  // Honeymoon
  'Kerala':       'https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=600&q=80',

  // Wildlife
  'Jim Corbett':  'https://images.unsplash.com/photo-1561361058-c24cecae35ca?w=600&q=80',
  'Ranthambore':  'https://images.unsplash.com/photo-1477764250597-dffe9f601ae8?w=600&q=80',
  'Kaziranga':    'https://images.unsplash.com/photo-1564760055775-d63b17a55c44?w=600&q=80',
  'Sundarbans':   'https://images.unsplash.com/photo-1448375240586-882707db888b?w=600&q=80',
}

const DEMAND_INFO = (score) => {
  if (!score && score !== 0) return null
  if (score >= 0.75) return { label: 'High Demand',   color: '#10b981', icon: '🔥' }
  if (score >= 0.5)  return { label: 'Medium Demand', color: '#f59e0b', icon: '📈' }
  return               { label: 'Low Demand',    color: '#ef4444', icon: '💤' }
}

const pkgImg = (pkg) =>
  DEST_IMAGES[pkg.destination] ||
  CATEGORY_IMAGES[pkg.category_name] ||
  'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=400&q=80'

// Safely convert a value that may be a string, array, or null/undefined into an array
const toArray = (val) => {
  if (!val) return []
  if (Array.isArray(val)) return val
  if (typeof val === 'string') return val.split('\n').map(s => s.trim()).filter(Boolean)
  return []
}

function PkgCard({ pkg, demandScore, showPersonalized }) {
  const d = DEMAND_INFO(demandScore ?? pkg.demand_score)
  const demandLabel = pkg.demand_label
    ? { label: pkg.demand_label + ' Demand',
        color: pkg.demand_label === 'High' ? '#10b981' : pkg.demand_label === 'Medium' ? '#f59e0b' : '#ef4444',
        icon:  pkg.demand_label === 'High' ? '🔥' : pkg.demand_label === 'Medium' ? '📈' : '💤' }
    : d

  return (
    <Link to={`/holidays/${pkg.id}`} className="pkg-list-card card animate-fadeInUp">
      <div className="pkg-list-img" style={{ background: `url(${pkgImg(pkg)}) center/cover` }} />
      <div className="pkg-list-body">
        <div>
          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginBottom: '0.5rem' }}>
            <div className="badge badge-primary">{pkg.category_name || 'Package'}</div>
            {demandLabel && (
              <div className="badge" style={{ background: `${demandLabel.color}22`, color: demandLabel.color, border: `1px solid ${demandLabel.color}44` }}>
                {demandLabel.icon} {demandLabel.label}
              </div>
            )}
            {showPersonalized && pkg.is_personalized && <div className="badge badge-warning">⭐ For You</div>}
          </div>
          <h3>{pkg.title}</h3>
          <p className="pkg-dest"><FiMapPin size={13} /> {pkg.destination}</p>
          <p className="pkg-desc">{toArray(pkg.highlights).slice(0, 2).join(' · ')}</p>
          <div className="pkg-chips">
            <span className="chip"><FiCalendar size={12} /> {pkg.duration_days} Days</span>
            <span className="chip"><FiUsers size={12} /> Max {pkg.max_persons}</span>
            {pkg.includes_meals  && <span className="chip">🍽 Meals</span>}
            {pkg.includes_hotel  && <span className="chip">🏨 Hotel</span>}
            {pkg.includes_flight && <span className="chip">✈ Flights</span>}
            {pkg.discount_percent > 0 && (
              <span className="chip" style={{ background: 'rgba(239,68,68,0.15)', color: '#ef4444' }}>
                {pkg.discount_percent}% OFF
              </span>
            )}
          </div>
        </div>
        <div className="pkg-list-price">
          {pkg.original_price && Number(pkg.original_price) > Number(pkg.price_per_person) && (
            <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', textDecoration: 'line-through' }}>
              ₹{Number(pkg.original_price).toLocaleString('en-IN')}
            </p>
          )}
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Per Person</p>
          <p className="price price-highlight">₹{Number(pkg.price_per_person).toLocaleString('en-IN')}</p>
          <div className="btn btn-primary btn-sm" style={{ marginTop: '0.75rem' }}>
            View Details <FiArrowRight />
          </div>
        </div>
      </div>
    </Link>
  )
}

export default function HolidayPackages() {
  const [packages, setPackages]     = useState([])
  const [allPackages, setAllPackages] = useState([])
  const [categories, setCategories] = useState([])
  const [featured, setFeatured]     = useState([])
  const [loading, setLoading]       = useState(true)
  const [selectedCat, setSelectedCat] = useState('')
  const [search, setSearch]         = useState('')
  const [demandScores, setDemandScores] = useState({})
  const [aiQuery, setAiQuery]       = useState('')
  const [aiLoading, setAiLoading]   = useState(false)
  const [aiResult, setAiResult]     = useState(null)
  // Track which package IDs we've already fired a demand request for (avoids stale-closure duplicates)
  const demandRequested = useRef(new Set())

  // load demand score for current month per package
  const loadDemand = (pkgs) => {
    pkgs.slice(0, 12).forEach(pkg => {
      if (demandRequested.current.has(pkg.id)) return
      demandRequested.current.add(pkg.id)
      mlAPI.getDemandForecast(pkg.id)
        .then(r => {
          const m = new Date().getMonth() + 1
          const item = (r.data.forecast || []).find(f => f.month === m)
          if (item) setDemandScores(p => ({ ...p, [pkg.id]: item.demand_score }))
        }).catch(() => {})
    })
  }

  useEffect(() => {
    Promise.all([
      holidaysAPI.getPackages(),
      holidaysAPI.getCategories(),
      holidaysAPI.getFeatured(),
    ]).then(([a, b, c]) => {
      const pkgs = a.data.results || a.data || []
      setPackages(pkgs); setAllPackages(pkgs)
      setCategories(b.data.results || b.data || [])
      setFeatured(c.data.results || c.data || [])
    }).catch(() => toast.error('Failed to load packages'))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => { if (packages.length) loadDemand(packages) }, [packages])

  const handleCategoryFilter = async (catId) => {
    setSelectedCat(catId); setSearch(''); setAiResult(null)
    setLoading(true)
    try {
      const res = await holidaysAPI.getPackages(catId ? { category: catId } : {})
      const pkgs = res.data.results || res.data || []
      setPackages(pkgs); setAllPackages(pkgs)
    } catch { toast.error('Filter failed') }
    finally { setLoading(false) }
  }

  const handleAiSearch = async (e) => {
    e.preventDefault()
    if (!aiQuery.trim()) return
    setAiLoading(true); setAiResult(null); setSearch('')
    try {
      const res = await mlAPI.smartSearch(aiQuery)
      setAiResult(res.data)
      if (!res.data.results?.length) toast('No packages found', { icon: '🔍' })
    } catch { toast.error('AI search failed') }
    finally { setAiLoading(false) }
  }

  const clearAi = () => { setAiResult(null); setAiQuery('') }

  const filteredPackages = search.trim()
    ? allPackages.filter(p =>
        p.title?.toLowerCase().includes(search.toLowerCase()) ||
        p.destination?.toLowerCase().includes(search.toLowerCase()) ||
        p.category_name?.toLowerCase().includes(search.toLowerCase()))
    : packages

  return (
    <div className="holidays-page">
      {/* ── HERO ── */}
      <div className="holidays-hero">
        <div className="holidays-hero-bg" />
        <div className="container holidays-hero-content">
          <div className="badge badge-warning"><BsSun /> Holiday Packages</div>
          <h1>Curated Holiday<br /><span className="grad-text">Experiences</span></h1>
          <p>Discover all-inclusive packages for every budget and dream destination</p>

          {/* Normal search */}
          <div className="holidays-search-bar glass">
            <FiSearch />
            <input placeholder="Search destinations..." value={search}
              onChange={e => { setSearch(e.target.value); setAiResult(null) }} />
          </div>

          {/* AI Smart Search */}
          <form onSubmit={handleAiSearch} className="ai-search-bar glass">
            <FiZap style={{ color: '#818cf8', flexShrink: 0 }} />
            <input
              placeholder='✨ AI: "beach under 10000" · "honeymoon 15k-25k" · "adventure with flights"'
              value={aiQuery}
              onChange={e => setAiQuery(e.target.value)}
            />
            <button type="submit" className="btn btn-primary btn-sm" disabled={aiLoading}>
              {aiLoading
                ? <div className="spinner" style={{ width: 14, height: 14, borderWidth: 2 }} />
                : <><FiZap size={12} /> AI Search</>}
            </button>
          </form>
        </div>
      </div>

      <div className="container">

        {/* ── AI RESULTS ── */}
        {aiResult && (
          <section className="section" style={{ paddingBottom: '1rem' }}>
            <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: '1rem', gap: '1rem' }}>
              <div>
                <h2 className="section-heading" style={{ marginBottom: '0.35rem' }}>
                  🤖 AI Results
                  <span style={{ fontSize: '0.72rem', background: 'rgba(99,102,241,0.15)', color: '#818cf8', padding: '2px 10px', borderRadius: '20px', marginLeft: '0.6rem', verticalAlign: 'middle' }}>
                    {aiResult.ai_powered ? 'Gemini Powered' : 'Smart Search'}
                  </span>
                </h2>
                {aiResult.summary && (
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
                    📋 {aiResult.summary}
                  </p>
                )}
                {aiResult.relaxed && (
                  <p style={{ fontSize: '0.82rem', color: '#f59e0b', marginBottom: '0.5rem' }}>
                    ⚠️ Exact filters yielded no results — showing closest matches
                  </p>
                )}
                {/* Parsed filter chips */}
                <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
                  {aiResult.parsed_query?.max_price && (
                    <span className="chip">💰 Under ₹{Number(aiResult.parsed_query.max_price).toLocaleString('en-IN')}</span>
                  )}
                  {aiResult.parsed_query?.min_price && (
                    <span className="chip">💰 Min ₹{Number(aiResult.parsed_query.min_price).toLocaleString('en-IN')}</span>
                  )}
                  {aiResult.parsed_query?.category && <span className="chip">🏷 {aiResult.parsed_query.category}</span>}
                  {aiResult.parsed_query?.destination && <span className="chip">📍 {aiResult.parsed_query.destination}</span>}
                  {aiResult.parsed_query?.includes_flight && <span className="chip">✈ With Flights</span>}
                  {aiResult.parsed_query?.duration_days && <span className="chip">📅 {aiResult.parsed_query.duration_days} Days</span>}
                </div>
              </div>
              <button className="btn btn-outline btn-sm" onClick={clearAi} style={{ flexShrink: 0 }}>✕ Clear</button>
            </div>

            {aiResult.results?.length === 0 ? (
              <div className="empty-state card">
                <BsSun size={40} style={{ opacity: 0.3, marginBottom: '1rem' }} />
                <h3>No packages found</h3>
                <p>Try a different budget, category or destination</p>
              </div>
            ) : (
              <div className="packages-list">
                {aiResult.results.map(pkg => (
                  <PkgCard key={pkg.id} pkg={pkg} showPersonalized />
                ))}
              </div>
            )}
          </section>
        )}

        {/* ── NORMAL VIEW (hidden when AI results shown) ── */}
        {!aiResult && (
          <>
            {/* Featured */}
            {featured.length > 0 && !search && !selectedCat && (
              <section className="section">
                <h2 className="section-heading">✨ Featured Packages</h2>
                <div className="featured-grid">
                  {featured.slice(0, 3).map(pkg => (
                    <Link key={pkg.id} to={`/holidays/${pkg.id}`} className="featured-card"
                      style={{ backgroundImage: `url(${pkgImg(pkg)})`, backgroundSize: 'cover', backgroundPosition: 'center' }}>
                      <div className="featured-card-overlay" />
                      <div className="featured-card-content">
                        <span className="badge badge-primary">{pkg.category_name || 'Featured'}</span>
                        <h3>{pkg.title}</h3>
                        <p><FiMapPin size={12} /> {pkg.destination}</p>
                        <div className="featured-meta">
                          <span><FiCalendar size={12} /> {pkg.duration_days} Days</span>
                          <span><FiUsers size={12} /> {pkg.max_persons} Persons</span>
                        </div>
                        <div className="featured-price">
                          <span>From</span>
                          <strong>₹{Number(pkg.price_per_person).toLocaleString('en-IN')}</strong>
                          <span>/ person</span>
                        </div>
                      </div>
                    </Link>
                  ))}
                </div>
              </section>
            )}

            {/* Category Tabs */}
            {categories.length > 0 && (
              <div className="category-tabs">
                <button className={`category-tab ${selectedCat === '' ? 'category-tab--active' : ''}`}
                  onClick={() => handleCategoryFilter('')}>All</button>
                {categories.map(cat => (
                  <button key={cat.id}
                    className={`category-tab ${selectedCat === String(cat.id) ? 'category-tab--active' : ''}`}
                    onClick={() => handleCategoryFilter(String(cat.id))}>
                    {cat.name}
                  </button>
                ))}
              </div>
            )}

            {/* All Packages */}
            <section style={{ paddingBottom: '5rem' }}>
              <h2 className="section-heading">
                {selectedCat
                  ? `${categories.find(c => String(c.id) === selectedCat)?.name || ''} Packages`
                  : 'All Packages'}
                {filteredPackages.length > 0 && (
                  <span style={{ fontSize: '0.85rem', fontWeight: 400, color: 'var(--text-muted)', marginLeft: '0.5rem' }}>
                    ({filteredPackages.length} found)
                  </span>
                )}
              </h2>

              {loading ? (
                <div className="loading-container"><div className="spinner" /><p>Loading packages...</p></div>
              ) : filteredPackages.length === 0 ? (
                <div className="empty-state card">
                  <BsSun size={48} style={{ opacity: 0.3, marginBottom: '1rem' }} />
                  <h3>No packages found</h3>
                  <p>Try a different category or search term</p>
                </div>
              ) : (
                <div className="packages-list">
                  {filteredPackages.map(pkg => (
                    <PkgCard key={pkg.id} pkg={pkg} demandScore={demandScores[pkg.id]} />
                  ))}
                </div>
              )}
            </section>
          </>
        )}
      </div>
    </div>
  )
}
