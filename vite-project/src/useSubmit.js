import { useState } from 'react'

export default function useSubmit(action) {
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const onSubmit = async (event) => {
    event.preventDefault()
    const form = event.currentTarget
    setError('')
    setBusy(true)
    try {
      await action(Object.fromEntries(new FormData(form)), form)
    } catch (problem) {
      setError(problem.status ? problem.message : 'Cannot reach the server. Please try again.')
    } finally {
      setBusy(false)
    }
  }
  return { onSubmit, error, busy }
}