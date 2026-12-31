import { useState } from 'react'
import { api } from '../api.js'
import useSubmit from '../useSubmit.js'
import Field from './Field.jsx'

export default function Contact() {
  const [sent, setSent] = useState(false)
  const { onSubmit, error, busy } = useSubmit(async (body, form) => {
    setSent(false)
    await api('/contact/', { method: 'POST', body })
    form.reset()
    setSent(true)
  })

  return (
    <section id="contact" className="py-20 px-6 bg-white border-t border-gray-200">
      <div className="mx-auto max-w-2xl">
        <h2 className="text-4xl md:text-5xl font-bold text-pink-700 mb-6">Contact Us</h2>
        <form onSubmit={onSubmit} className="space-y-4">
          <Field label="Name" name="name" maxLength={120} required />
          <Field label="Email" name="email" type="email" required />
          <Field label="Message" name="message" as="textarea" rows={4} maxLength={2000} required />
          {error && <p role="alert" className="text-red-700">{error}</p>}
          {sent && <p role="status" className="text-green-700">Thank you. Your message was received.</p>}
          <button className="button" disabled={busy}>{busy ? 'Sending…' : 'Send Message'}</button>
        </form>
      </div>
    </section>
  )
}