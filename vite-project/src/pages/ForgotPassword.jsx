import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'
import AuthCard from '../components/AuthCard.jsx'
import Field from '../components/Field.jsx'
import useSubmit from '../useSubmit.js'

export default function ForgotPassword() {
  const [message, setMessage] = useState('')
  const { onSubmit, error, busy } = useSubmit(async (body) => {
    const data = await api('/auth/password/forgot/', { method: 'POST', body })
    setMessage(data.detail)
  })

  return (
    <AuthCard title="Forgot password">
      <form onSubmit={onSubmit} className="space-y-4">
        <Field label="Email" name="email" type="email" autoComplete="email" required />
        {error && <p role="alert" className="text-red-700 text-sm">{error}</p>}
        {message && <p role="status" className="text-green-700 text-sm">{message}</p>}
        <button className="button w-full" disabled={busy}>{busy ? 'Sending…' : 'Send reset link'}</button>
      </form>
      <p className="mt-4 text-center text-sm">
        <Link to="/login" className="text-pink-700 underline">Back to log in</Link>
      </p>
    </AuthCard>
  )
}