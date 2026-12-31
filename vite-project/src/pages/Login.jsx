import { Link, Navigate, useLocation } from 'react-router-dom'
import { useAuth } from '../auth/context.js'
import AuthCard from '../components/AuthCard.jsx'
import Field from '../components/Field.jsx'
import useSubmit from '../useSubmit.js'

export default function Login() {
  const { user, login } = useAuth()
  const location = useLocation()
  const { onSubmit, error, busy } = useSubmit(login)
  if (user) return <Navigate to={location.state?.from ?? '/account'} replace />

  return (
    <AuthCard title="Log in">
      <form onSubmit={onSubmit} className="space-y-4">
        <Field label="Email" name="email" type="email" autoComplete="email" required />
        <Field label="Password" name="password" type="password" autoComplete="current-password" required />
        <p className="text-right text-sm">
          <Link to="/forgot-password" className="text-pink-700 underline">Forgot password?</Link>
        </p>
        {error && <p role="alert" className="text-red-700 text-sm">{error}</p>}
        <button className="button w-full" disabled={busy}>{busy ? 'Logging in…' : 'Log in'}</button>
      </form>
      <p className="mt-4 text-center text-sm">
        New here? <Link to="/register" className="text-pink-700 underline">Create an account</Link>
      </p>
    </AuthCard>
  )
}