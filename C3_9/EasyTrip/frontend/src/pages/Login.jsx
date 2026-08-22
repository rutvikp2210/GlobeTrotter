import { useState, useEffect, useRef } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import toast from 'react-hot-toast'
import { FiMail, FiLock, FiEye, FiEyeOff, FiArrowRight, FiShield } from 'react-icons/fi'
import './Auth.css'

const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID || ''

export default function Login() {
  const { login, googleLogin } = useAuth()
  const navigate   = useNavigate()

  const [form, setForm]       = useState({ username: '', password: '' })
  const [otp, setOtp]         = useState('')
  const [showPw, setShowPw]   = useState(false)
  const [loading, setLoading] = useState(false)
  // step: 'credentials' | 'otp'
  const [step, setStep]       = useState('credentials')
  const [maskedEmail, setMaskedEmail] = useState('')
  const [previewUrl, setPreviewUrl]   = useState('')
  const googleBtnRef = useRef(null)

  // ── Load Google Identity Services script ───────────────────────────────────
  useEffect(() => {
    if (!GOOGLE_CLIENT_ID) return

    const script = document.createElement('script')
    script.src = 'https://accounts.google.com/gsi/client'
    script.async = true
    script.defer = true
    script.onload = () => {
      if (window.google && googleBtnRef.current) {
        window.google.accounts.id.initialize({
          client_id: GOOGLE_CLIENT_ID,
          callback: handleGoogleCredential,
          ux_mode: 'popup',
        })
        window.google.accounts.id.renderButton(googleBtnRef.current, {
          type: 'standard',
          theme: 'outline',
          size: 'large',
          text: 'continue_with',
          shape: 'rectangular',
          logo_alignment: 'left',
          width: 370,
        })
      }
    }
    document.head.appendChild(script)
    return () => { document.head.removeChild(script) }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  // ── Google credential callback ─────────────────────────────────────────────
  const handleGoogleCredential = async (googleResp) => {
    setLoading(true)
    try {
      const res = await fetch('/api/auth/google/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id_token: googleResp.credential }),
      })
      const data = await res.json()
      if (!res.ok) throw data
      localStorage.setItem('mmt_token', data.token)
      localStorage.setItem('mmt_user', JSON.stringify(data.user))
      if (typeof googleLogin === 'function') googleLogin(data)
      toast.success(data.created ? 'Account created! Welcome 🎉' : 'Welcome back!')
      navigate('/')
    } catch (err) {
      toast.error(err?.error || err?.detail || 'Google login failed.')
    } finally {
      setLoading(false)
    }
  }

  // ── Step 1: submit username + password ──────────────────────────────────
  const handleCredentials = async (e) => {
    e.preventDefault()
    if (!form.username || !form.password) { toast.error('Please fill in all fields'); return }
    setLoading(true)
    const result = await login({ username: form.username, password: form.password })
    setLoading(false)

    if (result.otp_required) {
      setMaskedEmail(result.email || '')
      setPreviewUrl(result.preview_url || '')
      setStep('otp')
      toast.success(`OTP sent to ${result.email}`)
      return
    }
    if (result.success) {
      toast.success('Welcome back!')
      navigate('/')
      return
    }
    const err = result.error
    toast.error(typeof err === 'string' ? err : err?.non_field_errors?.[0] || err?.detail || 'Login failed')
  }

  // ── Step 2: submit OTP ───────────────────────────────────────────────────
  const handleOTP = async (e) => {
    e.preventDefault()
    if (otp.length !== 6) { toast.error('Enter the 6-digit OTP'); return }
    setLoading(true)
    const result = await login({ username: form.username, password: form.password, otp })
    setLoading(false)

    if (result.success) {
      toast.success('Login successful!')
      navigate('/')
      return
    }
    const err = result.error
    toast.error(typeof err === 'string' ? err : err?.error || err?.non_field_errors?.[0] || 'Invalid OTP')
  }

  const resendOTP = async () => {
    setOtp('')
    setLoading(true)
    await login({ username: form.username, password: form.password })
    setLoading(false)
    toast.success('New OTP sent!')
  }

  return (
    <div className="auth-page">
      <div className="auth-bg-orb auth-bg-orb--1" />
      <div className="auth-bg-orb auth-bg-orb--2" />

      <div className="auth-card glass">
        <div className="auth-logo">
          <div className="auth-logo-icon">✈</div>
          <span>EasyTrip</span>
        </div>

        {/* ── STEP 1: Credentials ── */}
        {step === 'credentials' && (
          <>
            <div className="auth-header">
              <h1>Welcome Back</h1>
              <p>Sign in to access your bookings and account</p>
            </div>

            <form onSubmit={handleCredentials} className="auth-form">
              <div className="form-group">
                <label className="form-label">Username</label>
                <div className="auth-input-wrap">
                  <FiMail className="auth-input-icon" />
                  <input
                    className="form-input"
                    placeholder="Enter your username"
                    value={form.username}
                    onChange={e => setForm(p => ({ ...p, username: e.target.value }))}
                    style={{ paddingLeft: '2.75rem' }}
                    autoComplete="username"
                  />
                </div>
              </div>

              <div className="form-group">
                <label className="form-label">Password</label>
                <div className="auth-input-wrap">
                  <FiLock className="auth-input-icon" />
                  <input
                    className="form-input"
                    type={showPw ? 'text' : 'password'}
                    placeholder="Enter your password"
                    value={form.password}
                    onChange={e => setForm(p => ({ ...p, password: e.target.value }))}
                    style={{ paddingLeft: '2.75rem', paddingRight: '2.75rem' }}
                    autoComplete="current-password"
                  />
                  <button type="button" className="auth-toggle-pw" onClick={() => setShowPw(!showPw)}>
                    {showPw ? <FiEyeOff /> : <FiEye />}
                  </button>
                </div>
              </div>

              <button type="submit" className="btn btn-primary w-full auth-submit" disabled={loading}>
                {loading ? <><div className="spinner" style={{width:16,height:16,borderWidth:2}} /> Sending OTP...</> : <>Continue <FiArrowRight /></>}
              </button>
            </form>

            {/* Google Sign-In divider + button */}
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, margin: '1.25rem 0', color: 'var(--text-muted)', fontSize: '0.82rem' }}>
              <span style={{ flex: 1, height: 1, background: 'rgba(255,255,255,0.15)' }} />
              or continue with
              <span style={{ flex: 1, height: 1, background: 'rgba(255,255,255,0.15)' }} />
            </div>

            {GOOGLE_CLIENT_ID ? (
              <div ref={googleBtnRef} style={{ display: 'flex', justifyContent: 'center' }} />
            ) : (
              <div style={{ textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.8rem', padding: '0.5rem', border: '1px dashed rgba(255,255,255,0.2)', borderRadius: 8 }}>
                Google login not configured.<br/>
                <span style={{ fontSize: '0.72rem' }}>Add VITE_GOOGLE_CLIENT_ID to frontend .env</span>
              </div>
            )}
          </>
        )}

        {/* ── STEP 2: OTP ── */}
        {step === 'otp' && (
          <>
            <div className="auth-header">
              <div style={{ fontSize: '2.5rem', marginBottom: '0.5rem' }}>🔐</div>
              <h1>Enter OTP</h1>
              <p>
                We sent a 6-digit code to<br />
                <strong style={{ color: 'var(--primary-light, #818cf8)' }}>{maskedEmail}</strong>
              </p>
            </div>

            <form onSubmit={handleOTP} className="auth-form">
              <div className="form-group">
                <label className="form-label">
                  <FiShield style={{ marginRight: 4 }} /> One-Time Password
                </label>
                <input
                  className="form-input otp-input"
                  placeholder="Enter 6-digit OTP"
                  value={otp}
                  onChange={e => setOtp(e.target.value.replace(/\D/g, '').slice(0, 6))}
                  maxLength={6}
                  autoFocus
                  style={{ textAlign: 'center', fontSize: '1.5rem', letterSpacing: '0.5rem', fontWeight: 700 }}
                />
                <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.4rem' }}>
                  OTP is valid for 10 minutes
                </p>
              </div>

              <button type="submit" className="btn btn-primary w-full auth-submit" disabled={loading || otp.length !== 6}>
                {loading ? <><div className="spinner" style={{width:16,height:16,borderWidth:2}} /> Verifying...</> : <>Verify & Login <FiArrowRight /></>}
              </button>

              <div style={{ textAlign: 'center', marginTop: '0.75rem' }}>
                <button type="button" className="btn btn-ghost btn-sm" onClick={resendOTP} disabled={loading}>
                  Resend OTP
                </button>
                <button type="button" className="btn btn-ghost btn-sm" onClick={() => { setStep('credentials'); setOtp('') }} style={{ marginLeft: '0.5rem' }}>
                  ← Change Account
                </button>
              </div>
            </form>
          </>
        )}

        <p className="auth-footer">
          Don't have an account? <Link to="/register">Sign up</Link>
        </p>
      </div>
    </div>
  )
}
