import { useCallback, useEffect, useState } from 'react'
import { Navigate } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth/context.js'
import AuthCard from '../components/AuthCard.jsx'
import Field from '../components/Field.jsx'
import useSubmit from '../useSubmit.js'

export default function Organiser() {
  const { user, ready } = useAuth()
  const allowed = user && user.role !== 'patient'
  const [camps, setCamps] = useState([])
  const [open, setOpen] = useState(null) // { id, people }
  const [message, setMessage] = useState('')

  const load = useCallback(() => {
    api('/organiser/camps/').then(setCamps).catch((problem) => setMessage(problem.message))
  }, [])

  useEffect(() => { if (allowed) load() }, [allowed, load])

  const { onSubmit, error, busy } = useSubmit(async (body, form) => {
    setMessage('')
    await api('/organiser/camps/', { method: 'POST', body })
    form.reset()
    setMessage('Camp added. It will be public after an administrator verifies it.')
    load()
  })

  if (!ready) return <AuthCard title="Loading…" />
  if (!user) return <Navigate to="/login" replace state={{ from: '/organiser' }} />
  if (!allowed) return <AuthCard title="Organisers only">This page is for camp organiser accounts.</AuthCard>

  const show = async (id) => {
    if (open?.id === id) return setOpen(null)
    await api(`/organiser/camps/${id}/bookings/`)
      .then((people) => setOpen({ id, people }))
      .catch((problem) => setMessage(problem.message))
  }

  const attended = async (bookingId) => {
    setMessage('')
    try {
      const person = await api(`/organiser/bookings/${bookingId}/attended/`, { method: 'POST' })
      setOpen((current) => ({ ...current, people: current.people.map((p) => (p.id === person.id ? person : p)) }))
    } catch (problem) {
      setMessage(problem.message)
    }
  }

  return (
    <main className="min-h-screen bg-pink-50 px-4 pt-24 pb-12">
      <div className="mx-auto max-w-3xl">
        <h1 className="text-3xl font-bold text-pink-700 mb-6 text-center">Organiser dashboard</h1>

        <form onSubmit={onSubmit} className="bg-white rounded-2xl shadow p-6 grid gap-3 sm:grid-cols-2">
          <Field label="Camp title" name="title" maxLength={150} required />
          <Field label="Venue" name="venue" maxLength={200} required />
          <Field label="City" name="city" required />
          <Field label="District" name="district" required />
          <Field label="Date" name="date" type="date" required />
          <Field label="Slots" name="capacity" type="number" min={1} required />
          <Field label="Start time" name="start_time" type="time" required />
          <Field label="End time" name="end_time" type="time" required />
          <Field label="Fee in rupees (0 = free)" name="fee" type="number" min={0} defaultValue={0} required />
          <Field label="Official notice link (optional)" name="source_url" type="url" />
          <div className="sm:col-span-2">
            <Field label="Description" name="description" as="textarea" rows={3} />
          </div>
          {error && <p role="alert" className="sm:col-span-2 text-red-700">{error}</p>}
          <button className="button sm:col-span-2" disabled={busy}>{busy ? 'Adding…' : 'Add camp'}</button>
        </form>

        {message && <p role="status" className="mt-4 text-center font-semibold text-pink-700">{message}</p>}

        <h2 className="mt-8 text-2xl font-bold text-gray-900">My camps</h2>
        {camps.length === 0 && <p className="mt-2">No camps yet.</p>}
        {camps.map((camp) => (
          <article key={camp.id} className="mt-4 bg-white rounded-2xl shadow p-6">
            <h3 className="text-xl font-bold">{camp.title}</h3>
            <p className="text-gray-700">{camp.date} · {camp.venue}, {camp.city}</p>
            <p className="text-gray-700">{camp.booked} of {camp.capacity} booked</p>
            <p className={camp.is_verified ? 'text-green-700' : 'text-amber-700'}>
              {camp.is_verified ? 'Verified and public' : 'Waiting for verification'}
            </p>
            <button onClick={() => show(camp.id)} className="mt-2 text-pink-700 underline">
              {open?.id === camp.id ? 'Hide registrations' : 'View registrations'}
            </button>
            {open?.id === camp.id && (
              <ul className="mt-3 divide-y">
                {open.people.length === 0 && <li>No registrations yet.</li>}
                {open.people.map((person) => (
                  <li key={person.id} className="py-2 flex flex-wrap justify-between gap-2">
                    <span>{person.name} · {person.phone || person.email}</span>
                    {person.status === 'attended'
                      ? <span className="text-green-700">Attended</span>
                      : <button onClick={() => attended(person.id)} className="text-pink-700 underline">Mark attended</button>}
                  </li>
                ))}
              </ul>
            )}
          </article>
        ))}
      </div>
    </main>
  )
}