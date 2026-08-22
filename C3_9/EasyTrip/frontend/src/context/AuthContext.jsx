import { createContext, useContext, useState, useEffect } from 'react'
import { authAPI } from '../api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const u = localStorage.getItem('user')
      return u ? JSON.parse(u) : null
    } catch { return null }
  })
  const [token, setToken] = useState(() => localStorage.getItem('token'))
  const [loading, setLoading] = useState(false)

  const login = async (credentials) => {
    setLoading(true)
    try {
      const res = await authAPI.login(credentials)
      // OTP required — step 1 response
      if (res.data.otp_required) {
        return {
          otp_required: true,
          email: res.data.email,
          message: res.data.message,
          preview_url: res.data.preview_url || null,
        }
      }
      // Full login — step 2 response
      const { token: tk, user: u } = res.data
      localStorage.setItem('token', tk)
      localStorage.setItem('user', JSON.stringify(u))
      setToken(tk)
      setUser(u)
      return { success: true }
    } catch (err) {
      return { success: false, error: err.response?.data || 'Login failed' }
    } finally {
      setLoading(false)
    }
  }

  const register = async (data) => {
    setLoading(true)
    try {
      const res = await authAPI.register(data)
      const { token: tk, user: u } = res.data
      localStorage.setItem('token', tk)
      localStorage.setItem('user', JSON.stringify(u))
      setToken(tk)
      setUser(u)
      return { success: true }
    } catch (err) {
      return { success: false, error: err.response?.data || 'Registration failed' }
    } finally {
      setLoading(false)
    }
  }

  const logout = async () => {
    try { await authAPI.logout() } catch {}
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    setToken(null)
    setUser(null)
  }

  const refreshProfile = async () => {
    try {
      const res = await authAPI.getProfile()
      setUser(res.data)
      localStorage.setItem('user', JSON.stringify(res.data))
    } catch {}
  }

  return (
    <AuthContext.Provider value={{ user, token, loading, login, register, logout, refreshProfile, isAuthenticated: !!token }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
