import { useState, useEffect } from 'react'
import { mlAPI } from '../api'
import './WeatherDemandWidget.css'

const MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

const demandColor  = s => s >= 0.75 ? '#10b981' : s >= 0.5 ? '#f59e0b' : '#ef4444'
const demandLabel  = s => s >= 0.75 ? 'High'    : s >= 0.5 ? 'Medium'  : 'Low'
const weatherIcon  = s => s >= 0.8  ? '☀️'      : s >= 0.6 ? '⛅'      : s >= 0.4 ? '🌦️' : '🌧️'
const demandBg     = s => s >= 0.75 ? 'rgba(16,185,129,0.12)' : s >= 0.5 ? 'rgba(245,158,11,0.12)' : 'rgba(239,68,68,0.12)'

export default function WeatherDemandWidget({ packageId, destination }) {
  const [forecast, setForecast] = useState([])
  const [loading, setLoading]   = useState(true)
  const [hovered, setHovered]   = useState(null)
  const currentMonth = new Date().getMonth() + 1   // 1-indexed

  useEffect(() => {
    if (!packageId) return
    mlAPI.getDemandForecast(packageId)
      .then(r => setForecast(r.data.forecast || []))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [packageId])

  if (loading) return (
    <div className="wdw-card card">
      <div className="wdw-title-row">
        <span className="wdw-icon-big">🌦️</span>
        <div>
          <h3 className="wdw-title">Best Time to Visit</h3>
          <p className="wdw-sub">Loading weather data...</p>
        </div>
      </div>
      <div className="wdw-loading"><div className="spinner" style={{width:18,height:18,borderWidth:2}}/></div>
    </div>
  )

  if (!forecast.length) return null

  const best   = [...forecast].sort((a,b) => b.demand_score - a.demand_score)[0]
  const worst  = [...forecast].sort((a,b) => a.demand_score - b.demand_score)[0]
  const curr   = forecast.find(f => f.month === currentMonth)
  const maxScore = Math.max(...forecast.map(f => f.demand_score))

  return (
    <div className="wdw-card card">
      {/* Header */}
      <div className="wdw-title-row">
        <span className="wdw-icon-big">🌦️</span>
        <div>
          <h3 className="wdw-title">Best Time to Visit {destination}</h3>
          <p className="wdw-sub">Month-wise travel demand based on real weather data + ML</p>
        </div>
      </div>

      {/* Summary chips */}
      <div className="wdw-summary">
        <div className="wdw-chip" style={{ background: 'rgba(16,185,129,0.12)', border: '1px solid rgba(16,185,129,0.3)' }}>
          <span>✅ Best</span>
          <strong>{MONTHS[best.month - 1]}</strong>
        </div>
        <div className="wdw-chip" style={{ background: 'rgba(239,68,68,0.12)', border: '1px solid rgba(239,68,68,0.3)' }}>
          <span>⚠️ Avoid</span>
          <strong>{MONTHS[worst.month - 1]}</strong>
        </div>
        {curr && (
          <div className="wdw-chip" style={{ background: demandBg(curr.demand_score), border: `1px solid ${demandColor(curr.demand_score)}44` }}>
            <span>📅 This Month</span>
            <strong style={{ color: demandColor(curr.demand_score) }}>
              {weatherIcon(curr.demand_score)} {demandLabel(curr.demand_score)}
            </strong>
          </div>
        )}
      </div>

      {/* Bar chart */}
      <div className="wdw-chart">
        {forecast.map(item => {
          const isCurrent = item.month === currentMonth
          const isHovered = hovered === item.month
          const barH = Math.max(8, (item.demand_score / maxScore) * 90)

          return (
            <div
              key={item.month}
              className={`wdw-col ${isCurrent ? 'wdw-col--active' : ''}`}
              onMouseEnter={() => setHovered(item.month)}
              onMouseLeave={() => setHovered(null)}
            >
              {/* Tooltip */}
              {isHovered && (
                <div className="wdw-tooltip">
                  <p className="wdw-tt-month">{MONTHS[item.month - 1]}</p>
                  <p className="wdw-tt-score" style={{ color: demandColor(item.demand_score) }}>
                    {weatherIcon(item.demand_score)} {demandLabel(item.demand_score)}
                  </p>
                  <p className="wdw-tt-val">Score: {Math.round(item.demand_score * 100)}%</p>
                </div>
              )}

              <span className="wdw-emoji">{weatherIcon(item.demand_score)}</span>

              <div className="wdw-bar-bg">
                <div
                  className="wdw-bar"
                  style={{
                    height: `${barH}px`,
                    background: isCurrent
                      ? `linear-gradient(180deg, #6366f1, ${demandColor(item.demand_score)})`
                      : demandColor(item.demand_score),
                    opacity: isHovered ? 1 : 0.85,
                  }}
                />
              </div>

              <span className="wdw-lbl">{MONTHS[item.month - 1]}</span>
              {isCurrent && <div className="wdw-now-dot" title="Current month" />}
            </div>
          )
        })}
      </div>

      {/* Legend */}
      <div className="wdw-legend">
        <span className="wdw-leg-item"><span style={{color:'#10b981',fontWeight:700}}>●</span> High demand</span>
        <span className="wdw-leg-item"><span style={{color:'#f59e0b',fontWeight:700}}>●</span> Medium</span>
        <span className="wdw-leg-item"><span style={{color:'#ef4444',fontWeight:700}}>●</span> Low</span>
        <span className="wdw-leg-item"><span style={{color:'#6366f1',fontWeight:700}}>▌</span> Current month</span>
        <span className="wdw-powered">⚡ Weather API + ML Model</span>
      </div>
    </div>
  )
}
