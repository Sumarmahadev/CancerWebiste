import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useAuth } from '../auth/context.js'

function Logo() {
  return (
    <Link to="/" className="flex items-center gap-2 shrink-0">
      <svg viewBox="0 0 32 32" className="h-9 w-9" aria-hidden="true">
        <circle cx="16" cy="16" r="16" fill="#db2777" />
        <path d="M11 26 C16 19 22 13 21 9 C20 5 12 5 11 9 C10 13 16 19 21 26" fill="none" stroke="#fff" strokeWidth="3.2" strokeLinecap="round" />
      </svg>
      <span className="text-lg font-bold text-pink-700 whitespace-nowrap">Cancer Care</span>
    </Link>
  )
}

export default function Navbar() {
  const { user, ready } = useAuth()
  const { pathname, hash } = useLocation()
  const here = pathname + hash
  // The menu remembers which page it was opened on, so moving to another page closes it.
  const [openedAt, setOpenedAt] = useState(null)
  const open = openedAt === here
  const close = () => setOpenedAt(null)

  const links = [
    ['/help', 'Ask for help'],
    ['/camps', 'Find camps'],
    ['/schemes', 'Financial help'],
    ['/donate', 'Donate blood'],
    ['/request-blood', 'Request blood'],
    ['/#about', 'Our mission'],
    ['/#contact', 'Support'],
  ]
  if (user) {
    links.push(['/care', 'My care'], ['/bookings', 'My bookings'])
    if (user.role !== 'patient') links.push(['/organiser', 'Dashboard'])
    if (user.role === 'admin') links.push(['/stats', 'Statistics'])
  }

  const item = 'block rounded-lg px-3 py-3 xl:py-1.5 whitespace-nowrap hover:bg-pink-50 hover:text-pink-700 transition'
  // Links to a section of the home page need a normal <a> so the browser scrolls there.
  const render = ([to, label]) => (
    <li key={to}>
      {to.includes('#')
        ? <a href={to} className={item} onClick={close}>{label}</a>
        : <Link to={to} className={`${item} ${pathname === to ? 'text-pink-700 font-bold' : ''}`} onClick={close}>{label}</Link>}
    </li>
  )

  return (
    <nav className="fixed top-0 left-0 w-full bg-white/95 backdrop-blur-lg shadow-md z-50 text-left text-sm font-medium text-gray-800">
      <div className="flex items-center justify-between gap-4 px-4 py-3">
        <Logo />
        <button
          type="button"
          className="xl:hidden rounded-lg p-2 text-pink-700 hover:bg-pink-50"
          aria-label={open ? 'Close menu' : 'Open menu'}
          aria-expanded={open}
          aria-controls="menu"
          onClick={() => setOpenedAt(open ? null : here)}
        >
          <svg viewBox="0 0 24 24" className="h-7 w-7" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
            <path d={open ? 'M6 6l12 12M18 6L6 18' : 'M4 7h16M4 12h16M4 17h16'} />
          </svg>
        </button>

        <ul
          id="menu"
          className={`${open ? 'block' : 'hidden'} absolute top-full left-0 w-full max-h-[75vh] overflow-y-auto border-t bg-white p-3 shadow-lg
            xl:static xl:flex xl:w-auto xl:max-h-none xl:flex-wrap xl:justify-end xl:items-center xl:gap-1 xl:overflow-visible xl:border-0 xl:bg-transparent xl:p-0 xl:shadow-none`}
        >
          {links.map(render)}
          {ready && (user
            ? render(['/account', 'My account'])
            : <>
                {render(['/login', 'Log in'])}
                <li>
                  <Link to="/register" className="block rounded-full bg-pink-600 px-5 py-3 xl:py-2 text-center text-white hover:bg-pink-700" onClick={close}>Sign up</Link>
                </li>
              </>)}
        </ul>
      </div>
    </nav>
  )
}