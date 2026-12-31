import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth/context.js'
import Field from '../components/Field.jsx'

export default function Camps() {
  const { user, ready } = useAuth()
  const [camps, setCamps] = useState(null)
  const [filters, setFilters] = useState({ city: '', date: '' })
  const [message, setMessage] = useState('')

  const load = useCallback(() => {
    api(`/camps/?${new URLSearchParams(filters)}`)
      .then(setCamps)
      .catch(() => { setCamps([]); setMessage('Could not load camps. Is the server running?') })
  }, [filters])

  useEffect(() => { if (ready) load() }, [ready, user, load])

  const search = (event) => {
    event.preventDefault()
    setMessage('')
    setFilters(Object.fromEntries(new FormData(event.currentTarget)))
  }

  const book = async (camp) => {
    try {
      await api(`/camps/${camp.id}/book/`, { method: 'POST' })
      setMessage(`Booked: ${camp.title}`)
    } catch (problem) {
      setMessage(problem.message)
    }
    load()
  }

  return (
    <main className="min-h-screen bg-pink-50 px-4 pt-24 pb-12">
      <div className="mx-auto max-w-3xl">
        <h1 className="text-3xl font-bold text-pink-700 mb-6 text-center">Find a screening camp</h1>
        <form onSubmit={search} className="bg-white rounded-2xl shadow p-4 grid gap-3 sm:grid-cols-[1fr_1fr_auto] sm:items-end">
          <Field label="City or district" name="city" />
          <Field label="Date" name="date" type="date" />
          <button className="button">Search</button>
        </form>
        {message && <p role="status" className="mt-4 text-center font-semibold text-pink-700">{message}</p>}
        {camps === null && <p className="mt-6 text-center">Loading…</p>}
        {camps?.length === 0 && <p className="mt-6 text-center">No upcoming camps found.</p>}
        {camps?.map((camp) => (
          <article key={camp.id} className="mt-4 bg-white rounded-2xl shadow p-6">
            {camp.is_sample && <p className="text-xs font-bold text-amber-700">DEMO DATA: not a real camp</p>}
            <h2 className="text-xl font-bold text-gray-900">{camp.title}</h2>
            <p className="text-gray-700">{camp.venue}, {camp.city}</p>
            <p className="text-gray-700">{camp.date} · {camp.start_time.slice(0, 5)} to {camp.end_time.slice(0, 5)}</p>
            <p className="text-gray-700">{camp.fee ? `₹${camp.fee}` : 'Free'} · {camp.slots_left} slots left</p>
            {camp.source_url && <a href={camp.source_url} target="_blank" rel="noreferrer" className="text-pink-700 underline">Official notice</a>}
            <div className="mt-4">
              {camp.booked_by_me ? (
                <Link to="/bookings" className="font-semibold text-green-700 underline">You have booked this</Link>
              ) : !user ? (
                <Link to="/login" state={{ from: '/camps' }} className="button inline-block">Log in to book</Link>
              ) : (
                <button className="button" disabled={camp.slots_left === 0} onClick={() => book(camp)}>
                  {camp.slots_left === 0 ? 'Full' : 'Book a slot'}
                </button>
              )}
            </div>
          </article>
        ))}
      </div>
    </main>
  )
}