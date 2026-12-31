import { Link, Navigate } from 'react-router-dom'
import { useAuth } from '../auth/context.js'
import AuthCard from '../components/AuthCard.jsx'
import Field from '../components/Field.jsx'
import useSubmit from '../useSubmit.js'

export default function Register() {
  const { user, register } = useAuth()
  const { onSubmit, error, busy } = useSubmit(register)
  if (user) return <Navigate to="/account" replace />

  return (
    <AuthCard title="Create account">
      <form onSubmit={onSubmit} className="space-y-4">
        <Field label="Full name" name="full_name" autoComplete="name" required />
        <Field label="Email" name="email" type="email" autoComplete="email" required />
        <Field label="Password (at least 8 characters)" name="password" type="password" autoComplete="new-password" minLength={8} required />
        <Field label="City" name="city" autoComplete="address-level2" />
        <Field label="I am a" name="role" as="select">
          <option value="patient">Patient or family member</option>
          <option value="organiser">Screening camp organiser</option>
        </Field>
        <Field label="Preferred language" name="preferred_language" as="select">
          <option value="en">English</option>
          <option value="kn">ಕನ್ನಡ (Kannada)</option>
          <option value="hi">हिन्दी (Hindi)</option>
        </Field>
        {error && <p role="alert" className="text-red-700 text-sm">{error}</p>}
        <button className="button w-full" disabled={busy}>{busy ? 'Creating…' : 'Sign up'}</button>
      </form>
      <p className="mt-4 text-center text-sm">
        Already registered? <Link to="/login" className="text-pink-700 underline">Log in</Link>
      </p>
    </AuthCard>
  )
}