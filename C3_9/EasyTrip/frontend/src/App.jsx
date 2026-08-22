import { Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import Navbar from './components/Navbar'
import Footer from './components/Footer'
import Home from './pages/Home'
import FlightSearch from './pages/FlightSearch'
import HotelSearch from './pages/HotelSearch'
import TrainSearch from './pages/TrainSearch'
import BusSearch from './pages/BusSearch'
import HolidayPackages from './pages/HolidayPackages'
import HolidayDetail from './pages/HolidayDetail'
import Login from './pages/Login'
import Register from './pages/Register'
import Profile from './pages/Profile'
import MyBookings from './pages/MyBookings'
import BookingDetail from './pages/BookingDetail'
import HotelDetail from './pages/HotelDetail'
import ProtectedRoute from './components/ProtectedRoute'
import ItineraryBuilder from './pages/ItineraryBuilder'
import ItineraryDetail from './pages/ItineraryDetail'

// Admin
import AdminLayout from './pages/admin/AdminLayout'
import AdminLogin from './pages/admin/AdminLogin'
import AdminDashboard from './pages/admin/AdminDashboard'
import AdminUsers from './pages/admin/AdminUsers'
import AdminBookings from './pages/admin/AdminBookings'
import AdminPayments from './pages/admin/AdminPayments'
import AdminPromos from './pages/admin/AdminPromos'
import AdminPackages from './pages/admin/AdminPackages'
import AdminAnalytics from './pages/admin/AdminAnalytics'
import { useAuth } from './context/AuthContext'

function AdminRoute({ children }) {
  const { user, isAuthenticated } = useAuth()
  if (!isAuthenticated) return <Navigate to="/admin/login" replace />
  if (!user?.is_staff)  return <Navigate to="/admin/login" replace />
  return children
}

export default function App() {
  return (
    <AuthProvider>
      <div className="app-layout">
        <Routes>
          {/* ── Admin Routes (no Navbar/Footer) ── */}
          <Route path="/admin/login" element={<AdminLogin />} />
          <Route path="/admin" element={<AdminRoute><AdminLayout /></AdminRoute>}>
            <Route index          element={<AdminDashboard />} />
            <Route path="analytics" element={<AdminAnalytics />} />
            <Route path="users"     element={<AdminUsers />} />
            <Route path="bookings"  element={<AdminBookings />} />
            <Route path="payments"  element={<AdminPayments />} />
            <Route path="packages"  element={<AdminPackages />} />
            <Route path="promos"    element={<AdminPromos />} />
          </Route>

          {/* ── Public Routes (flat, with Navbar + Footer) ── */}
          <Route path="/" element={<><Navbar /><main className="main-content"><Home /></main><Footer /></>} />
          <Route path="/flights"       element={<><Navbar /><main className="main-content"><FlightSearch /></main><Footer /></>} />
          <Route path="/hotels"        element={<><Navbar /><main className="main-content"><HotelSearch /></main><Footer /></>} />
          <Route path="/hotels/:id"    element={<><Navbar /><main className="main-content"><HotelDetail /></main><Footer /></>} />
          <Route path="/trains"        element={<><Navbar /><main className="main-content"><TrainSearch /></main><Footer /></>} />
          <Route path="/buses"         element={<><Navbar /><main className="main-content"><BusSearch /></main><Footer /></>} />
          <Route path="/holidays"      element={<><Navbar /><main className="main-content"><HolidayPackages /></main><Footer /></>} />
          <Route path="/holidays/:id"  element={<><Navbar /><main className="main-content"><HolidayDetail /></main><Footer /></>} />
          <Route path="/login"         element={<><Navbar /><main className="main-content"><Login /></main><Footer /></>} />
          <Route path="/register"      element={<><Navbar /><main className="main-content"><Register /></main><Footer /></>} />
          <Route path="/profile"       element={<><Navbar /><main className="main-content"><ProtectedRoute><Profile /></ProtectedRoute></main><Footer /></>} />
          <Route path="/my-bookings"   element={<><Navbar /><main className="main-content"><ProtectedRoute><MyBookings /></ProtectedRoute></main><Footer /></>} />
          <Route path="/bookings/:id"  element={<><Navbar /><main className="main-content"><ProtectedRoute><BookingDetail /></ProtectedRoute></main><Footer /></>} />
          <Route path="/itinerary"     element={<><Navbar /><main className="main-content"><ProtectedRoute><ItineraryBuilder /></ProtectedRoute></main><Footer /></>} />
          <Route path="/itinerary/:id" element={<><Navbar /><main className="main-content"><ProtectedRoute><ItineraryDetail /></ProtectedRoute></main><Footer /></>} />
          <Route path="*"              element={<Navigate to="/" replace />} />
        </Routes>
      </div>
    </AuthProvider>
  )
}
