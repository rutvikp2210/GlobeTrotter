// Builds a passengers[] payload (list of {name, age, gender}) expected by the
// booking endpoints. The current UI only collects a passenger *count*, so we
// fill in sensible defaults using the logged-in user's name for passenger 1.
export function buildPassengers(count, user) {
  const n = Math.max(1, parseInt(count) || 1)
  const primaryName = user
    ? `${user.first_name || ''} ${user.last_name || ''}`.trim() || user.username
    : 'Passenger 1'

  return Array.from({ length: n }, (_, i) => ({
    name: i === 0 ? primaryName : `Passenger ${i + 1}`,
    age: 30,
    gender: 'M',
  }))
}
