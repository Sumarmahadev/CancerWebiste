import { useCallback, useEffect, useState } from 'react'
import { Navigate } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth/context.js'
import AuthCard from '../components/AuthCard.jsx'
import Field from '../components/Field.jsx'
import useSubmit from '../useSubmit.js'

const GROUPS = ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+']

export default function RequestBlood() {
  const { user, ready } = useAuth()
  const [requests, setRequests] = useState([])
  const [message, setMessage] = useState('')

  const load = useCallback(() => {
    api('/blood-requests/').then(setRequests).catch((problem) => setMessage(problem.message))
  }, [])

  useEffect(() => { if (user) load() }, [user, load])

  const { onSubmit, error, busy } = useSubmit(async (body, form) => {
    setMessage('')
    await api('/blood-requests/', { method: 'POST', body })
    form.reset()
    setMessage('Request saved. Donors will see it after an administrator verifies it.')
    load()
  })

  if (!ready) return <AuthCard title="Loading…" />
  if (!user) return <Navigate to="/login" replace state={{ from: '/request-blood' }} />

  const close = async (id) => {
    if (!window.confirm('Close this request?')) return
    await api(`/blood-requests/${id}/close/`, { method: 'POST' }).catch((problem) => setMessage(problem.message))
    load()
  }

  return (
    <AuthCard title="Request blood">
      <p className="mb-4 rounded bg-amber-50 p-3 text-sm text-amber-900">In an emergency, contact the hospital blood bank first. This site cannot guarantee a donor.</p>
      <form onSubmit={onSubmit} className="space-y-3">
        <Field label="Patient's blood group" name="blood_group" as="select">
          {GROUPS.map((group) => <option key={group}>{group}</option>)}
        </Field>
        <Field label="Needed" name="component" as="select">
          <option value="blood">Blood</option>
          <option value="platelets">Platelets</option>
        </Field>
        <Field label="Units" name="units" type="number" min={1} max={20} defaultValue={1} required />
        <Field label="Hospital" name="hospital" required />
        <Field label="City" name="city" defaultValue={user.city} required />
        <Field label="Needed by" name="needed_by" type="date" required />
        <Field label="Contact phone" name="phone" type="tel" defaultValue={user.phone} required />
        {error && <p role="alert" className="text-red-700 text-sm">{error}</p>}
        <button className="button w-full" disabled={busy}>Post request</button>
      </form>
      {message && <p role="status" className="mt-3 text-center text-pink-700">{message}</p>}

      <h2 className="mt-6 text-xl font-bold">My requests</h2>
      <button onClick={load} className="text-sm text-pink-700 underline">Refresh</button>
      {requests.map((item) => (
        <div key={item.id} className="border-b py-3 text-sm">
          <p className="font-bold">{item.blood_group} {item.component} · {item.hospital}</p>
          <p>{!item.is_open ? 'Closed' : item.is_verified ? 'Verified, visible to donors' : 'Waiting for verification'}</p>
          {item.donors.map((donor) => (
            <p key={donor.phone} className="text-green-700">{donor.name} ({donor.blood_group}): <a href={`tel:${donor.phone}`} className="underline">{donor.phone}</a></p>
          ))}
          {item.is_open && <button onClick={() => close(item.id)} className="text-pink-700 underline">Close request</button>}
        </div>
      ))}
    </AuthCard>
  )
}