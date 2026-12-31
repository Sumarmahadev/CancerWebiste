import { useState } from 'react'
import { Navigate, useLocation } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth/context.js'
import AuthCard from '../components/AuthCard.jsx'
import Field from '../components/Field.jsx'
import useSubmit from '../useSubmit.js'

const ROLES = { patient: 'Patient or family member', organiser: 'Camp organiser', admin: 'Administrator' }

export default function Account() {
  const { user, ready, setUser, logout } = useAuth()
  const location = useLocation()
  const [saved, setSaved] = useState(false)
  const { onSubmit, error, busy } = useSubmit(async (body) => {
    setSaved(false)
    setUser(await api('/auth/me/', { method: 'PATCH', body }))
    setSaved(true)
  })

  if (!ready) return <AuthCard title="Loading…" />
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />

  return (
    <AuthCard title="My account">
      <p className="text-center text-gray-600 mb-4">{user.email} · {ROLES[user.role]}</p>
      <form onSubmit={onSubmit} className="space-y-4">
        <Field label="Full name" name="full_name" defaultValue={user.full_name} required />
        <Field label="Phone" name="phone" type="tel" maxLength={15} defaultValue={user.phone} />
        <Field label="City" name="city" defaultValue={user.city} />
        {error && <p role="alert" className="text-red-700 text-sm">{error}</p>}
        {saved && <p role="status" className="text-green-700 text-sm">Saved.</p>}
        <button className="button w-full" disabled={busy}>Save changes</button>
      </form>
      <button onClick={logout} className="mt-4 w-full text-pink-700 underline">Log out</button>
    </AuthCard>
  )
}