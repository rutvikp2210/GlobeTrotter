import axios from 'axios'

// Base API URL - uses Vite proxy in dev, direct URL in prod
const API_BASE = '/api'

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
})

// Attach token on every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Token ${token}`
  }
  return config
})

// Handle 401 - auto logout
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// ===== AUTH =====
export const authAPI = {
  register: (data) => api.post('/auth/register/', data),
  login: (data) => api.post('/auth/login/', data),
  logout: () => api.post('/auth/logout/'),
  getProfile: () => api.get('/auth/profile/'),
  updateProfile: (data) => api.patch('/auth/profile/', data),
  getWallet: () => api.get('/auth/wallet/'),
  addWalletFunds: (amount) => api.post('/auth/wallet/', { amount }),
}

// ===== FLIGHTS =====
export const flightsAPI = {
  getAirports: (search) => api.get('/flights/airports/', { params: { search } }),
  getAirlines: () => api.get('/flights/airlines/'),
  search: (params) => api.get('/flights/search/', { params }),
  getDetail: (id) => api.get(`/flights/${id}/`),
  getSeats: (id) => api.get(`/flights/${id}/seats/`),
  getPopularRoutes: () => api.get('/flights/popular-routes/'),
}

// ===== HOTELS =====
export const hotelsAPI = {
  search: (params) => api.get('/hotels/search/', { params }),
  getDetail: (id) => api.get(`/hotels/${id}/`),
  getRooms: (id) => api.get(`/hotels/${id}/rooms/`),
  getAmenities: () => api.get('/hotels/amenities/'),
  getPopularDestinations: () => api.get('/hotels/popular-destinations/'),
}

// ===== TRAINS =====
export const trainsAPI = {
  getStations: (search) => api.get('/trains/stations/', { params: { search } }),
  search: (params) => api.get('/trains/search/', { params }),
  getDetail: (id) => api.get(`/trains/${id}/`),
}

// ===== BUSES =====
export const busesAPI = {
  search: (params) => api.get('/buses/search/', { params }),
  getDetail: (id) => api.get(`/buses/${id}/`),
  getSeats: (id) => api.get(`/buses/${id}/seats/`),
}

// ===== HOLIDAYS =====
export const holidaysAPI = {
  getPackages: (params) => api.get('/holidays/packages/', { params }),
  getPackageDetail: (id) => api.get(`/holidays/packages/${id}/`),
  getCategories: () => api.get('/holidays/categories/'),
  getFeatured: () => api.get('/holidays/featured/'),
}

// ===== BOOKINGS =====
export const bookingsAPI = {
  list: () => api.get('/bookings/'),
  getDetail: (id) => api.get(`/bookings/${id}/`),
  createFlight: (data) => api.post('/bookings/flight/create/', data),
  createHotel: (data) => api.post('/bookings/hotel/create/', data),
  createTrain: (data) => api.post('/bookings/train/create/', data),
  createBus: (data) => api.post('/bookings/bus/create/', data),
  createHoliday: (data) => api.post('/bookings/holiday/create/', data),
  cancel: (id) => api.post(`/bookings/${id}/cancel/`),
  validatePromo: (code) => api.post('/bookings/promo/validate/', { code }),
  listPromos: () => api.get('/bookings/promo/list/'),
}

// ===== PAYMENTS =====
export const paymentsAPI = {
  initiate: (data) => api.post('/payments/initiate/', data),
  history: () => api.get('/payments/history/'),
}

// ===== REVIEWS =====
export const reviewsAPI = {
  list: (params) => api.get('/reviews/', { params }),
  create: (data) => api.post('/reviews/create/', data),
  update: (id, data) => api.patch(`/reviews/${id}/`, data),
  delete: (id) => api.delete(`/reviews/${id}/`),
  markHelpful: (id) => api.post(`/reviews/${id}/helpful/`),
}

// ===== NOTIFICATIONS =====
export const notificationsAPI = {
  list: () => api.get('/notifications/'),
  markRead: (id) => api.post(`/notifications/${id}/read/`),
  markAllRead: () => api.post('/notifications/read/'),
  unreadCount: () => api.get('/notifications/unread-count/'),
}

// ===== ML =====
export const mlAPI = {
  getRecommendations: () => api.get('/ml/recommendations/'),
  getPricePrediction: (packageId) => api.get(`/ml/packages/${packageId}/predict-price/`),
  getSimilarPackages: (packageId) => api.get(`/ml/packages/${packageId}/similar/`),
  getDemandForecast: (packageId) => api.get(`/ml/packages/${packageId}/demand/`),
  smartSearch: (q) => api.get('/ml/search/', { params: { q } }),
}

// ===== ITINERARY =====
export const itineraryAPI = {
  listTrips: () => api.get('/itinerary/trips/'),
  getTrip: (id) => api.get(`/itinerary/trips/${id}/`),
  createTrip: (data) => api.post('/itinerary/trips/', data),
  updateTrip: (id, data) => api.patch(`/itinerary/trips/${id}/`, data),
  deleteTrip: (id) => api.delete(`/itinerary/trips/${id}/`),
  addStop: (tripId, data) => api.post(`/itinerary/trips/${tripId}/stops/`, data),
  updateStop: (tripId, stopId, data) => api.patch(`/itinerary/trips/${tripId}/stops/${stopId}/`, data),
  deleteStop: (tripId, stopId) => api.delete(`/itinerary/trips/${tripId}/stops/${stopId}/`),
  addActivity: (tripId, stopId, data) => api.post(`/itinerary/trips/${tripId}/stops/${stopId}/activities/`, data),
  deleteActivity: (tripId, stopId, actId) => api.delete(`/itinerary/trips/${tripId}/stops/${stopId}/activities/${actId}/`),
  getBudget: (tripId) => api.get(`/itinerary/trips/${tripId}/budget/`),
  updateBudget: (tripId, data) => api.patch(`/itinerary/trips/${tripId}/budget/`, data),
}

export default api
