import { useState } from 'react'
import { api } from '../api.js'
import Field from '../components/Field.jsx'
import useSubmit from '../useSubmit.js'

export default function Schemes() {
  const [result, setResult] = useState(null)
  const { onSubmit, error, busy } = useSubmit(async (body) => {
    setResult(null)
    setResult(await api('/schemes/check/', { method: 'POST', body }))
  })

  return (
    <main className="min-h-screen bg-pink-50 px-4 pt-24 pb-12">
      <div className="mx-auto max-w-3xl">
        <h1 className="text-3xl font-bold text-pink-700 mb-2 text-center">Find financial help</h1>
        <p className="text-center text-gray-600 mb-6">For cancer treatment. Your answers are not saved.</p>

        <form onSubmit={onSubmit} className="bg-white rounded-2xl shadow p-6 grid gap-3 sm:grid-cols-3">
          <Field label="Patient's age" name="age" type="number" min={0} max={120} required />
          <Field label="State" name="state" as="select">
            <option value="karnataka">Karnataka</option>
            <option value="other">Other state</option>
          </Field>
          <Field label="Ration card" name="card" as="select">
            <option value="antyodaya">Antyodaya (AAY)</option>
            <option value="bpl">BPL / Priority household</option>
            <option value="apl">APL</option>
            <option value="none">No ration card</option>
          </Field>
          {error && <p role="alert" className="sm:col-span-3 text-red-700">{error}</p>}
          <button className="button sm:col-span-3" disabled={busy}>{busy ? 'Checking…' : 'Show schemes'}</button>
        </form>

        {result && (
          <div aria-live="polite">
            <p className="mt-6 text-sm text-gray-600 text-center">
              This is a guide, not an approval. Rules last checked on {result.checked_on}.
            </p>
            {result.schemes.map((scheme) => (
              <article key={scheme.id} className="mt-4 bg-white rounded-2xl shadow p-6">
                <p className={`text-xs font-bold ${scheme.status === 'likely' ? 'text-green-700' : 'text-amber-700'}`}>
                  {scheme.status === 'likely' ? 'LIKELY ELIGIBLE' : 'CHECK ELIGIBILITY'}
                </p>
                <h2 className="text-xl font-bold text-gray-900">{scheme.name}</h2>
                <p className="text-gray-600 text-sm">{scheme.reason}</p>
                <p className="mt-2 text-gray-800">{scheme.benefit}</p>
                <h3 className="mt-3 font-semibold">Documents</h3>
                <ul className="list-disc pl-5 text-gray-700">
                  {scheme.documents.map((document) => <li key={document}>{document}</li>)}
                </ul>
                <p className="mt-3 text-gray-800">{scheme.apply}</p>
                <a href={scheme.source} target="_blank" rel="noreferrer" className="text-pink-700 underline">Official source</a>
              </article>
            ))}
          </div>
        )}
      </div>
    </main>
  )
}