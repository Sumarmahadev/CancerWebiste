import { useEffect, useState } from 'react'
import { Navigate } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth/context.js'
import AuthCard from '../components/AuthCard.jsx'

export default function Stats() {
  const { user, ready } = useAuth()
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const admin = user?.role === 'admin'

  useEffect(() => {
    if (admin) api('/stats/').then(setData).catch((problem) => setError(problem.message))
  }, [admin])

  if (!ready) return <AuthCard title="Loading…" />
  if (!user) return <Navigate to="/login" replace state={{ from: '/stats' }} />
  if (!admin) return <AuthCard title="Administrators only" />

  return (
    <AuthCard title="Statistics">
      {error && <p role="alert" className="text-red-700">{error}</p>}
      {data && (
        <>
          <dl className="space-y-2">
            {Object.entries(data.totals).map(([label, value]) => (
              <div key={label} className="flex justify-between border-b pb-1">
                <dt>{label}</dt>
                <dd className="font-bold">{value}</dd>
              </div>
            ))}
          </dl>
          <h2 className="mt-6 text-xl font-bold">Camps by district</h2>
          {data.districts.length === 0 && <p>No real camps yet.</p>}
          {data.districts.map((row) => (
            <p key={row.district} className="border-b py-1">
              {row.district}: {row.camps} total, {row.upcoming} upcoming
              {row.upcoming === 0 && <span className="text-amber-700"> (needs a camp)</span>}
            </p>
          ))}
        </>
      )}
    </AuthCard>
  )
}