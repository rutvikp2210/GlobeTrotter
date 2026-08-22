import api from './index'

export const adminAPI = {
  getDashboard:   ()         => api.get('/admin/dashboard/'),
  getAnalytics:   ()         => api.get('/admin/analytics/'),

  // Users
  getUsers:       (q = '')   => api.get('/admin/users/', { params: { q } }),
  getUser:        (id)       => api.get(`/admin/users/${id}/`),
  updateUser:     (id, data) => api.patch(`/admin/users/${id}/`, data),

  // Bookings
  getBookings:    (params)   => api.get('/admin/bookings/', { params }),
  getBooking:     (id)       => api.get(`/admin/bookings/${id}/`),
  updateBooking:  (id, data) => api.patch(`/admin/bookings/${id}/`, data),

  // Payments
  getPayments:    (params)   => api.get('/admin/payments/', { params }),

  // Promos
  getPromos:      ()         => api.get('/admin/promos/'),
  createPromo:    (data)     => api.post('/admin/promos/', data),
  updatePromo:    (id, data) => api.patch(`/admin/promos/${id}/`, data),
  deletePromo:    (id)       => api.delete(`/admin/promos/${id}/`),

  // Holiday Packages
  getPackages:    (q = '')   => api.get('/admin/packages/', { params: { q } }),
  updatePackage:  (id, data) => api.patch(`/admin/packages/${id}/`, data),
  deletePackage:  (id)       => api.delete(`/admin/packages/${id}/`),

  // ML
  retrainModels:  ()         => api.post('/ml/train/'),
}
