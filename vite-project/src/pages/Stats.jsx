import { useCallback, useEffect, useState } from 'react'
import { Navigate } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth/context.js'
import AuthCard from '../components/AuthCard.jsx'
import Field from '../components/Field.jsx'
import useSubmit from '../useSubmit.js'

const small = 'text-sm text-pink-700 underline'

export default function Care() {
  const { user, ready } = useAuth()
  const [appointments, setAppointments] = useState([])
  const [medicines, setMedicines] = useState([])
  const [message, setMessage] = useState('')

  const load = useCallback(() => {
    Promise.all([api('/care/appointments/'), api('/care/medicines/')])
      .then(([a, m]) => { setAppointments(a); setMedicines(m) })
      .catch((problem) => setMessage(problem.message))
  }, [])

  useEffect(() => { if (user) load() }, [user, load])

  const add = (path) => async (body, form) => {
    await api(path, { method: 'POST', body: { ...body, end_date: body.end_date || null } })
    form.reset()
    load()
  }
  const appointment = useSubmit(add('/care/appointments/'))
  const medicine = useSubmit(add('/care/medicines/'))

  if (!ready) return <AuthCard title="Loading…" />
  if (!user) return <Navigate to="/login" replace state={{ from: '/care' }} />

  const act = async (path, method) => {
    setMessage('')
    await api(path, { method }).catch((problem) => setMessage(problem.message))
    load()
  }
  const remove = (path) => window.confirm('Delete this entry?') && act(path, 'DELETE')

  return (
    <AuthCard title="My care">
      <p className="mb-4 text-center text-sm text-gray-600">
        Only your account can see these on the website. No alerts are sent, so keep a phone alarm too.
      </p>
      {message && <p role="alert" className="text-red-700">{message}</p>}

      <h2 className="text-xl font-bold">Medicines</h2>
      {medicines.map((item) => (
        <div key={item.id} className="border-b py-2">
          <p className="font-semibold">{item.time.slice(0, 5)} · {item.name}</p>
          <p className="text-sm text-gray-600">{item.instructions} From {item.start_date}{item.end_date && ` to ${item.end_date}`}</p>
          {item.taken_today
            ? <span className="mr-4 text-sm text-green-700">Taken today</span>
            : <button className={`${small} mr-4`} onClick={() => act(`/care/medicines/${item.id}/taken/`, 'POST')}>Mark taken today</button>}
          <button className={small} onClick={() => remove(`/care/medicines/${item.id}/`)}>Delete</button>
        </div>
      ))}
      <form onSubmit={medicine.onSubmit} className="mt-3 space-y-2">
        <Field label="Medicine name" name="name" maxLength={120} required />
        <Field label="Doctor's instructions" name="instructions" maxLength={200} />
        <Field label="Time" name="time" type="time" required />
        <Field label="Start date" name="start_date" type="date" required />
        <Field label="End date (optional)" name="end_date" type="date" />
        {medicine.error && <p role="alert" className="text-sm text-red-700">{medicine.error}</p>}
        <button className="button w-full" disabled={medicine.busy}>Add medicine</button>
      </form>

      <h2 className="mt-8 text-xl font-bold">Appointments</h2>
      {appointments.map((item) => (
        <div key={item.id} className="border-b py-2">
          <p className="font-semibold">{item.date} at {item.time.slice(0, 5)} · {item.title}</p>
          <p className="text-sm text-gray-600">{item.place}</p>
          <button className={small} onClick={() => remove(`/care/appointments/${item.id}/`)}>Delete</button>
        </div>
      ))}
      <form onSubmit={appointment.onSubmit} className="mt-3 space-y-2">
        <Field label="Appointment" name="title" maxLength={120} required />
        <Field label="Hospital or clinic" name="place" maxLength={150} />
        <Field label="Appointment date" name="date" type="date" required />
        <Field label="Appointment time" name="time" type="time" required />
        {appointment.error && <p role="alert" className="text-sm text-red-700">{appointment.error}</p>}
        <button className="button w-full" disabled={appointment.busy}>Add appointment</button>
      </form>
    </AuthCard>
  )
}