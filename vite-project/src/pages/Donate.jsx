import { useCallback, useEffect, useState } from 'react'
import { Navigate } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth/context.js'
import AuthCard from '../components/AuthCard.jsx'
import Field from '../components/Field.jsx'
import useSubmit from '../useSubmit.js'

const GROUPS = ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+']

export default function Donate() {
  const { user, ready } = useAuth()
  const [data, setData] = useState(null)
  const [message, setMessage] = useState('')

  const load = useCallback(() => {
    api('/donor/').then(setData).catch((problem) => setMessage(problem.message))
  }, [])

  useEffect(() => { if (user) load() }, [user, load])

  const { onSubmit, error, busy } = useSubmit(async (body) => {
    setMessage('')
    setData(await api('/donor/', { method: 'PUT', body: { ...body, available: 'available' in body, adult: 'adult' in body } }))
    setMessage('Saved.')
  })

  if (!ready) return <AuthCard title="Loading…" />
  if (!user) return <Navigate to="/login" replace state={{ from: '/donate' }} />
  if (!data) return <AuthCard title="Loading…">{message}</AuthCard>

  const act = async (id, method) => {
    setMessage('')
    try {
      await api(`/donor/requests/${id}/accept/`, { method })
    } catch (problem) {
      setMessage(problem.message)
    }
    load()
  }

  const donor = data.donor
  return (
    <AuthCard title="Become a donor">
      <form onSubmit={onSubmit} className="space-y-3">
        <Field label="Blood group" name="blood_group" as="select" defaultValue={donor?.blood_group}>
          {GROUPS.map((group) => <option key={group}>{group}</option>)}
        </Field>
        <Field label="City" name="city" defaultValue={donor?.city ?? user.city} required />
        <Field label="Phone" name="phone" type="tel" defaultValue={donor?.phone ?? user.phone} required />
        <label className="flex gap-2 text-sm"><input type="checkbox" name="available" defaultChecked={donor?.available ?? true} /> I am available to donate</label>
        <label className="flex gap-2 text-sm"><input type="checkbox" name="adult" defaultChecked={!!donor} required /> I am 18 or older, and my name and phone may be shared with a family I accept</label>
        {error && <p role="alert" className="text-red-700 text-sm">{error}</p>}
        <button className="button w-full" disabled={busy}>Save</button>
      </form>
      {message && <p role="status" className="mt-3 text-center text-pink-700">{message}</p>}
      <p className="mt-3 text-xs text-gray-600">The blood bank decides whether you can donate. Never accept or ask for payment.</p>

      <h2 className="mt-6 text-xl font-bold">Requests you can help with</h2>
      {data.requests.length === 0 && <p className="mt-2 text-sm">None right now.</p>}
      {data.requests.map((item) => (
        <div key={item.id} className="border-b py-3 text-sm">
          <p className="font-bold">{item.blood_group} {item.component}, {item.units} unit(s)</p>
          <p>{item.hospital}, {item.city} · needed by {item.needed_by}</p>
          {item.accepted ? (
            <>
              <p className="text-green-700">Contact {item.contact}: <a href={`tel:${item.phone}`} className="underline">{item.phone}</a></p>
              <button onClick={() => act(item.id, 'DELETE')} className="text-pink-700 underline">I can no longer help</button>
            </>
          ) : (
            <button onClick={() => window.confirm('Share your name and phone with this family?') && act(item.id, 'POST')} className="text-pink-700 underline">I can help</button>
          )}
        </div>
      ))}
    </AuthCard>
  )
}