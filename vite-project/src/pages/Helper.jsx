import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth/context.js'
import useSubmit from '../useSubmit.js'

const EXAMPLES = {
  en: ['Signs of breast cancer', 'HPV vaccine', 'Fever during chemo', 'Help with costs'],
  kn: ['ಸ್ತನ ಕ್ಯಾನ್ಸರ್ ಲಕ್ಷಣಗಳು', 'HPV ಲಸಿಕೆ', 'ಜ್ವರ', 'ಚಿಕಿತ್ಸೆಯ ಖರ್ಚು'],
  hi: ['स्तन कैंसर के लक्षण', 'HPV टीका', 'बुखार', 'इलाज का खर्च'],
}

export default function Helper() {
  const { user } = useAuth()
  const [chosen, setChosen] = useState('')
  const [chat, setChat] = useState([])
  const language = chosen || user?.preferred_language || 'en'

  const send = async (question) => {
    const reply = await api('/helper/ask/', { method: 'POST', body: { question, language } })
    setChat((current) => [...current, { question, ...reply }])
  }
  const { onSubmit, error, busy } = useSubmit(async ({ question }, form) => {
    await send(question)
    form.reset()
  })

  return (
    <main className="min-h-screen bg-pink-50 px-4 pt-24 pb-12">
      <div className="mx-auto max-w-2xl">
        <h1 className="text-3xl font-bold text-pink-700 text-center">Ask for help</h1>
        <p className="mt-2 mb-4 text-center text-sm text-gray-600">
          Checked answers to common questions. This is not a doctor and does not diagnose.
        </p>
        <select aria-label="Language" className="field" value={language} onChange={(e) => setChosen(e.target.value)}>
          <option value="en">English</option>
          <option value="kn">ಕನ್ನಡ</option>
          <option value="hi">हिन्दी</option>
        </select>

        <div className="mt-3 flex flex-wrap gap-2">
          {EXAMPLES[language].map((example) => (
            <button key={example} type="button" onClick={() => send(example).catch(() => {})} className="rounded-full border border-pink-300 bg-white px-4 py-1 text-sm text-pink-700">
              {example}
            </button>
          ))}
        </div>

        <div aria-live="polite">
          {chat.map((item, index) => (
            <div key={index} className="mt-4">
              <p className="ml-auto w-fit max-w-[85%] rounded-2xl bg-pink-600 px-4 py-2 text-white">{item.question}</p>
              <div className={`mt-2 max-w-[90%] rounded-2xl px-4 py-3 shadow ${item.urgent ? 'border-2 border-red-500 bg-red-50' : 'bg-white'}`}>
                <p className="text-gray-800">{item.answer}</p>
                {item.link && <Link to={item.link} className="mr-4 text-sm text-pink-700 underline">Open page</Link>}
                {item.source && <a href={item.source} target="_blank" rel="noreferrer" className="text-sm text-pink-700 underline">Source</a>}
              </div>
            </div>
          ))}
        </div>

        <form onSubmit={onSubmit} className="mt-4 flex gap-2">
          <input name="question" aria-label="Your question" placeholder="Type your question" maxLength={300} required className="field" />
          <button className="button" disabled={busy}>Ask</button>
        </form>
        {error && <p role="alert" className="mt-2 text-red-700">{error}</p>}
      </div>
    </main>
  )
}