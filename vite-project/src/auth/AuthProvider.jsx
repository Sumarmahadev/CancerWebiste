import { useEffect, useState } from 'react'
import { api, refreshSession, setAccessToken } from '../api.js'
import { AuthContext } from './context.js'

export default function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [ready, setReady] = useState(false)

  // On page load, restore the session from the HttpOnly cookie.
  useEffect(() => {
    refreshSession()
      .then((data) => setUser(data.user))
      .catch(() => {})
      .finally(() => setReady(true))
  }, [])

  const start = async (path, body) => {
    setAccessToken(null)
    const data = await api(path, { method: 'POST', body })
    setAccessToken(data.access)
    setUser(data.user)
  }

  const value = {
    user,
    ready,
    setUser,
    login: (body) => start('/auth/login/', body),
    register: (body) => start('/auth/register/', body),
    logout: async () => {
      await api('/auth/logout/', { method: 'POST' })
      setAccessToken(null)
      setUser(null)
    },
  }
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}