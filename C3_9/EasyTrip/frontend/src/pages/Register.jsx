import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import toast from 'react-hot-toast'
import { FiUser, FiMail, FiLock, FiPhone, FiEye, FiEyeOff, FiArrowRight } from 'react-icons/fi'
import './Auth.css'

export default function Register() {
  const { register } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({
    username: '',
    email: '',
    first_name: '',
    last_name: '',
    phone: '',
    password: '',
    password2: '',
  })
  const [showPw, setShowPw] = useState(false)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (form.password !== form.password2) {
      toast.error('Passwords do not match')
      return
    }
    if (form.password.length < 8) {
      toast.error('Password must be at least 8 characters')
      return
    }
    setLoading(true)
    const { password2, ...rest } = form
    const result = await register({ ...rest, confirm_password: password2 })
    setLoading(false)
    if (result.success) {
      toast.success('Account created! Welcome to EasyTrip!')
      navigate('/')
    } else {
      const err = result.error
      const firstErr = typeof err === 'string' ? err :
        Object.values(err || {})[0]?.[0] || 'Registration failed'
      toast.error(firstErr)
    }
  }

  const f = (key) => ({
    value: form[key],
    onChange: e => setForm(p => ({ ...p, [key]: e.target.value }))
  })

  return (
    <div className="auth-page">
      <div className="auth-bg-orb auth-bg-orb--1" />
      <div className="auth-bg-orb auth-bg-orb--2" />

      <div className="auth-card glass auth-card--wide">
        <div className="auth-logo">
          <div className="auth-logo-icon">🗺️</div>
          <span>EasyTrip</span>
        </div>

        <div className="auth-header">
          <h1>Create Account</h1>
          <p>Join thousands of happy travelers today</p>
        </div>

        <form onSubmit={handleSubmit} className="auth-form">
          <div className="auth-two-col">
            <div className="form-group">
              <label className="form-label">First Name</label>
              <div className="auth-input-wrap">
                <FiUser className="auth-input-icon" />
                <input className="form-input" placeholder="John" {...f('first_name')} style={{ paddingLeft: '2.75rem' }} />
              </div>
            </div>
            <div className="form-group">
              <label className="form-label">Last Name</label>
              <div className="auth-input-wrap">
                <FiUser className="auth-input-icon" />
                <input className="form-input" placeholder="Doe" {...f('last_name')} style={{ paddingLeft: '2.75rem' }} />
              </div>
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Username *</label>
            <div className="auth-input-wrap">
              <FiUser className="auth-input-icon" />
              <input className="form-input" placeholder="johndoe" {...f('username')} required style={{ paddingLeft: '2.75rem' }} autoComplete="username" />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Email Address *</label>
            <div className="auth-input-wrap">
              <FiMail className="auth-input-icon" />
              <input className="form-input" type="email" placeholder="john@example.com" {...f('email')} required style={{ paddingLeft: '2.75rem' }} autoComplete="email" />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Phone Number</label>
            <div className="auth-input-wrap">
              <FiPhone className="auth-input-icon" />
              <input className="form-input" type="tel" placeholder="+91 98765 43210" {...f('phone')} style={{ paddingLeft: '2.75rem' }} />
            </div>
          </div>

          <div className="auth-two-col">
            <div className="form-group">
              <label className="form-label">Password *</label>
              <div className="auth-input-wrap">
                <FiLock className="auth-input-icon" />
                <input
                  className="form-input"
                  type={showPw ? 'text' : 'password'}
                  placeholder="Min 8 characters"
                  {...f('password')}
                  required
                  style={{ paddingLeft: '2.75rem', paddingRight: '2.75rem' }}
                  autoComplete="new-password"
                />
                <button type="button" className="auth-toggle-pw" onClick={() => setShowPw(!showPw)}>
                  {showPw ? <FiEyeOff /> : <FiEye />}
                </button>
              </div>
            </div>
            <div className="form-group">
              <label className="form-label">Confirm Password *</label>
              <div className="auth-input-wrap">
                <FiLock className="auth-input-icon" />
                <input
                  className="form-input"
                  type={showPw ? 'text' : 'password'}
                  placeholder="Repeat password"
                  {...f('password2')}
                  required
                  style={{ paddingLeft: '2.75rem' }}
                  autoComplete="new-password"
                />
              </div>
            </div>
          </div>

          <button type="submit" className="btn btn-primary w-full auth-submit" disabled={loading}>
            {loading ? (
              <><div className="spinner" style={{ width: 18, height: 18, borderWidth: 2 }} /> Creating Account...</>
            ) : (
              <>Create Account <FiArrowRight /></>
            )}
          </button>
        </form>

        <p className="auth-switch">
          Already have an account? <Link to="/login">Sign in</Link>
        </p>
      </div>
    </div>
  )
}
