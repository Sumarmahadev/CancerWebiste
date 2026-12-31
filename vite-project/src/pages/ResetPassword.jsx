import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { api } from '../api.js'
import AuthCard from '../components/AuthCard.jsx'
import Field from '../components/Field.jsx'
import useSubmit from '../useSubmit.js'

export default function ResetPassword() {
  const [params] = useSearchParams()
  const [message, setMessage] = useState('')
  const { onSubmit, error, busy } = useSubmit(async ({ password, confirm }) => {
    if (password !== confirm) throw Object.assign(new Error('The passwords do not match.'), { status: 400 })
    const body = { uid: params.get('uid'), token: params.get('token'), password }
    const data = await api('/auth/password/reset/', { method: 'POST', body })
    setMessage(data.detail)
  })

  return (
    <AuthCard title="New password">
      {message ? (
        <p role="status" className="text-green-700 text-center">{message}</p>
      ) : (
        <form onSubmit={onSubmit} className="space-y-4">
          <Field label="New password" name="password" type="password" autoComplete="new-password" minLength={8} required />
          <Field label="Confirm password" name="confirm" type="password" autoComplete="new-password" minLength={8} required />
          {error && <p role="alert" className="text-red-700 text-sm">{error}</p>}
          <button className="button w-full" disabled={busy}>{busy ? 'Saving…' : 'Change password'}</button>
        </form>
      )}
      <p className="mt-4 text-center text-sm">
        <Link to="/login" className="text-pink-700 underline">Go to log in</Link>
      </p>
    </AuthCard>
  )
}