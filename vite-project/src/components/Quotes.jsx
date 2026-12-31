import { useCallback, useEffect, useState } from 'react'
import { api } from '../api.js'

export default function Quotes() {
  const [quote, setQuote] = useState('You are not alone in this.')
  const next = useCallback(() => {
    api('/quote/').then((data) => setQuote(data.quote)).catch(() => {})
  }, [])
  useEffect(() => { next() }, [next])

  return (
    <section id="quotes" className="py-20 px-6 bg-gradient-to-b from-pink-50 to-pink-100">
      <h2 className="text-4xl font-bold text-pink-700 mb-8">Words of Strength 💖</h2>
      <div className="mx-auto max-w-2xl bg-white shadow-xl rounded-3xl p-8">
        <p aria-live="polite" className="text-2xl italic text-gray-800 mb-6">{quote}</p>
        <button onClick={next} className="button">Another one</button>
      </div>
    </section>
  )
}