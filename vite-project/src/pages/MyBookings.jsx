import { useCallback, useEffect, useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth/context.js'
import AuthCard from '../components/AuthCard.jsx'

export default function MyBookings() {
  const { user, ready } = useAuth()
  const [bookings, setBookings] = useState(null)
  const [error, setError] = useState('')

  const load = useCallback(() => {
    api('/bookings/').then(setBookings).catch((problem) => setError(problem.message))
  }, [])

  useEffect(() => { if (user) load() }, [user, load])

  if (!ready) return <AuthCard title="Loading…" />
  if (!user) return <Navigate to="/login" replace state={{ from: '/bookings' }} />

  const cancel = async (id) => {
    if (!window.confirm('Cancel this booking?')) return
    setError('')
    await api(`/bookings/${id}/cancel/`, { method: 'POST' }).catch((problem) => setError(problem.message))
    load()
  }

  return (
    <AuthCard title="My bookings">
      {error && <p role="alert" className="text-red-700">{error}</p>}
      {bookings?.length === 0 && (
        <p className="text-center">No bookings yet. <Link to="/camps" className="text-pink-700 underline">Find a camp</Link></p>
      )}
      {bookings?.map((booking) => (
        <div key={booking.id} className="border-b py-3">
          <p className="font-bold">{booking.camp_title}</p>
          <p className="text-sm text-gray-700">{booking.venue}, {booking.city}</p>
          <p className="text-sm text-gray-700">{booking.date} at {booking.start_time.slice(0, 5)} · {booking.status}</p>
          {booking.status === 'booked' && (
            <button onClick={() => cancel(booking.id)} className="text-pink-700 underline text-sm">Cancel booking</button>
          )}
        </div>
      ))}
    </AuthCard>
  )
}