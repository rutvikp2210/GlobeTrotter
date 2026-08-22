import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'
import toast from 'react-hot-toast'
import { FiLock, FiUser, FiShield, FiEye, FiEyeOff } from 'react-icons/fi'
import { MdFlight } from 'react-icons/md'

export default function AdminLogin() {
  const { login } = useAuth()
  const navigate  = useNavigate()

  const [form, setForm]       = useState({ username: '', password: '' })
  const [otp, setOtp]         = useState('')
  const [showPw, setShowPw]   = useState(false)
  const [loading, setLoading] = useState(false)
  const [step, setStep]       = useState('credentials')   // 'credentials' | 'otp'
  const [maskedEmail, setMaskedEmail] = useState('')

  // Step 1 — send OTP
  const handleCredentials = async (e) => {
    e.preventDefault()
    setLoading(true)
    const result = await login({ username: form.username, password: form.password })
    setLoading(false)

    if (result.otp_required) {
      setMaskedEmail(result.email || '')
      setStep('otp')
      toast.success(`OTP sent to ${result.email}`)
      return
    }
    // Direct login (should not happen with OTP flow, but handle anyway)
    if (result.success) {
      const user = JSON.parse(localStorage.getItem('user') || '{}')
      if (!user.is_staff) {
        toast.error('Admin access only')
        localStorage.removeItem('token'); localStorage.removeItem('user')
        return
      }
      navigate('/admin')
      return
    }
    const err = result.error
    toast.error(typeof err === 'string' ? err : err?.non_field_errors?.[0] || err?.detail || 'Login failed')
  }

  // Step 2 — verify OTP
  const handleOTP = async (e) => {
    e.preventDefault()
    if (otp.length !== 6) { toast.error('Enter 6-digit OTP'); return }
    setLoading(true)
    const result = await login({ username: form.username, password: form.password, otp })
    setLoading(false)

    if (result.success) {
      const user = JSON.parse(localStorage.getItem('user') || '{}')
      if (!user.is_staff) {
        toast.error('You do not have admin access')
        localStorage.removeItem('token'); localStorage.removeItem('user')
        setStep('credentials'); setOtp('')
        return
      }
      toast.success('Welcome, Admin!')
      navigate('/admin')
      return
    }
    const err = result.error
    toast.error(typeof err === 'string' ? err : err?.error || 'Invalid OTP')
  }

  const resendOTP = async () => {
    setOtp(''); setLoading(true)
    await login({ username: form.username, password: form.password })
    setLoading(false)
    toast.success('New OTP sent!')
  }

  return (
    <div style={{
      minHeight: '100vh', background: '#0a0f1e',
      display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '1rem'
    }}>
      {/* Background orbs */}
      <div style={{ position: 'fixed', top: '-10%', left: '-10%', width: 400, height: 400,
        borderRadius: '50%', background: 'radial-gradient(circle, rgba(99,102,241,0.15), transparent 70%)', pointerEvents: 'none' }} />
      <div style={{ position: 'fixed', bottom: '-10%', right: '-10%', width: 400, height: 400,
        borderRadius: '50%', background: 'radial-gradient(circle, rgba(139,92,246,0.1), transparent 70%)', pointerEvents: 'none' }} />

      <div style={{
        width: '100%', maxWidth: 420,
        background: 'rgba(13,20,36,0.9)',
        border: '1px solid rgba(255,255,255,0.08)',
        borderRadius: 16, padding: '2.5rem',
        backdropFilter: 'blur(12px)', position: 'relative', zIndex: 1,
      }}>
        {/* Logo */}
        <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
          <div style={{
            width: 56, height: 56, borderRadius: '50%',
            background: 'linear-gradient(135deg,#6366f1,#8b5cf6)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            margin: '0 auto 0.75rem', fontSize: '1.5rem'
          }}>
            <MdFlight color="#fff" size={28} />
          </div>
          <h1 style={{ color: '#e2e8f0', fontSize: '1.4rem', fontWeight: 800, margin: 0 }}>EasyTrip</h1>
          <p style={{ color: '#64748b', fontSize: '0.82rem', margin: '0.25rem 0 0' }}>Admin Panel</p>
        </div>

        {step === 'credentials' && (
          <>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1.5rem',
              background: 'rgba(99,102,241,0.1)', border: '1px solid rgba(99,102,241,0.2)',
              borderRadius: 8, padding: '0.625rem 0.875rem' }}>
              <FiShield color="#818cf8" size={14} />
              <span style={{ color: '#818cf8', fontSize: '0.78rem' }}>OTP will be sent to your registered email</span>
            </div>

            <form onSubmit={handleCredentials}>
              <div style={{ marginBottom: '1rem' }}>
                <label style={{ display: 'block', fontSize: '0.78rem', color: '#94a3b8', marginBottom: 4 }}>Username</label>
                <div style={{ position: 'relative' }}>
                  <FiUser style={{ position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)', color: '#64748b' }} size={15} />
                  <input
                    style={{ width: '100%', background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.1)',
                      color: '#e2e8f0', borderRadius: 8, padding: '0.625rem 0.875rem 0.625rem 2.5rem',
                      fontSize: '0.9rem', outline: 'none', boxSizing: 'border-box' }}
                    placeholder="Admin username"
                    value={form.username}
                    onChange={e => setForm(p => ({ ...p, username: e.target.value }))}
                    required autoComplete="username"
                  />
                </div>
              </div>

              <div style={{ marginBottom: '1.5rem' }}>
                <label style={{ display: 'block', fontSize: '0.78rem', color: '#94a3b8', marginBottom: 4 }}>Password</label>
                <div style={{ position: 'relative' }}>
                  <FiLock style={{ position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)', color: '#64748b' }} size={15} />
                  <input
                    style={{ width: '100%', background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.1)',
                      color: '#e2e8f0', borderRadius: 8, padding: '0.625rem 2.5rem',
                      fontSize: '0.9rem', outline: 'none', boxSizing: 'border-box' }}
                    type={showPw ? 'text' : 'password'}
                    placeholder="Password"
                    value={form.password}
                    onChange={e => setForm(p => ({ ...p, password: e.target.value }))}
                    required autoComplete="current-password"
                  />
                  <button type="button" onClick={() => setShowPw(p => !p)}
                    style={{ position: 'absolute', right: 12, top: '50%', transform: 'translateY(-50%)',
                      background: 'none', border: 'none', color: '#64748b', cursor: 'pointer' }}>
                    {showPw ? <FiEyeOff size={15} /> : <FiEye size={15} />}
                  </button>
                </div>
              </div>

              <button type="submit" disabled={loading}
                style={{ width: '100%', background: 'linear-gradient(135deg,#6366f1,#8b5cf6)',
                  color: '#fff', border: 'none', borderRadius: 8, padding: '0.75rem',
                  fontSize: '0.95rem', fontWeight: 600, cursor: loading ? 'not-allowed' : 'pointer',
                  opacity: loading ? 0.7 : 1, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem' }}>
                {loading
                  ? <><div style={{ width:16,height:16,borderRadius:'50%',border:'2px solid rgba(255,255,255,0.3)',borderTopColor:'#fff',animation:'spin 0.7s linear infinite' }} /> Sending OTP...</>
                  : <><FiShield size={15} /> Send OTP</>}
              </button>
            </form>
          </>
        )}

        {step === 'otp' && (
          <>
            <div style={{ textAlign: 'center', marginBottom: '1.5rem' }}>
              <div style={{ fontSize: '2.5rem', marginBottom: '0.5rem' }}>🔐</div>
              <h3 style={{ color: '#e2e8f0', margin: '0 0 0.25rem' }}>Enter OTP</h3>
              <p style={{ color: '#64748b', fontSize: '0.82rem', margin: 0 }}>
                Sent to <strong style={{ color: '#818cf8' }}>{maskedEmail}</strong>
              </p>
            </div>

            <form onSubmit={handleOTP}>
              <div style={{ marginBottom: '1.5rem' }}>
                <label style={{ display: 'block', fontSize: '0.78rem', color: '#94a3b8', marginBottom: 4 }}>6-Digit OTP</label>
                <input
                  style={{ width: '100%', background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(99,102,241,0.4)',
                    color: '#e2e8f0', borderRadius: 8, padding: '0.875rem',
                    fontSize: '1.75rem', fontWeight: 800, outline: 'none',
                    textAlign: 'center', letterSpacing: '0.75rem', boxSizing: 'border-box' }}
                  placeholder="------"
                  value={otp}
                  onChange={e => setOtp(e.target.value.replace(/\D/g,'').slice(0,6))}
                  maxLength={6} autoFocus
                />
                <p style={{ fontSize: '0.72rem', color: '#64748b', marginTop: '0.4rem', textAlign: 'center' }}>Valid for 10 minutes</p>
              </div>

              <button type="submit" disabled={loading || otp.length !== 6}
                style={{ width: '100%', background: otp.length === 6 ? 'linear-gradient(135deg,#6366f1,#8b5cf6)' : 'rgba(99,102,241,0.3)',
                  color: '#fff', border: 'none', borderRadius: 8, padding: '0.75rem',
                  fontSize: '0.95rem', fontWeight: 600, cursor: (loading||otp.length!==6) ? 'not-allowed' : 'pointer',
                  marginBottom: '0.75rem' }}>
                {loading ? 'Verifying...' : 'Verify & Login'}
              </button>

              <div style={{ display: 'flex', gap: '0.5rem' }}>
                <button type="button" onClick={resendOTP} disabled={loading}
                  style={{ flex: 1, background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.1)',
                    color: '#94a3b8', borderRadius: 8, padding: '0.6rem', fontSize: '0.82rem', cursor: 'pointer' }}>
                  Resend OTP
                </button>
                <button type="button" onClick={() => { setStep('credentials'); setOtp('') }}
                  style={{ flex: 1, background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.1)',
                    color: '#94a3b8', borderRadius: 8, padding: '0.6rem', fontSize: '0.82rem', cursor: 'pointer' }}>
                  ← Back
                </button>
              </div>
            </form>
          </>
        )}

        <style>{`@keyframes spin{to{transform:rotate(360deg)}}`}</style>
      </div>
    </div>
  )
}
