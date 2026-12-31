import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

const PHRASES = ['Hope', 'Strength', 'Awareness']
const IMAGES = [11, 12, 13, 14, 15].map((n) => `/images/awareness${n}.png`)

function TypingHeading() {
  const [text, setText] = useState('')
  const [index, setIndex] = useState(0)
  const [deleting, setDeleting] = useState(false)

  useEffect(() => {
    const word = PHRASES[index]
    let delay = deleting ? 60 : 120
    if (!deleting && text === word) delay = 1500
    if (deleting && text === '') delay = 400

    const timer = setTimeout(() => {
      if (!deleting && text === word) setDeleting(true)
      else if (deleting && text === '') {
        setDeleting(false)
        setIndex((index + 1) % PHRASES.length)
      } else setText(word.slice(0, text.length + (deleting ? -1 : 1)))
    }, delay)
    return () => clearTimeout(timer)
  }, [text, index, deleting])

  return (
    <h1 aria-label="Hope. Strength. Awareness." className="min-h-[1.3em] text-5xl md:text-6xl font-extrabold mb-6 drop-shadow-lg text-gradient">
      {text}
      <span className="blinking-cursor"></span>
    </h1>
  )
}

export default function Hero() {
  const [slide, setSlide] = useState(0)

  useEffect(() => {
    const timer = setInterval(() => setSlide((s) => (s + 1) % IMAGES.length), 6000)
    return () => clearInterval(timer)
  }, [])

  return (
    <header className="relative min-h-screen overflow-hidden flex flex-col justify-center items-center px-6 pt-16 text-white">
      {IMAGES.map((src, i) => (
        <div
          key={src}
          className={`absolute inset-0 bg-cover bg-center transition-opacity duration-[2000ms] ${i === slide ? 'opacity-100' : 'opacity-0'}`}
          style={{ backgroundImage: `url(${src})` }}
        />
      ))}
      <div className="absolute inset-0 bg-gradient-to-b from-black/50 via-black/50 to-black/80"></div>

      <div className="relative z-10 max-w-3xl fade-up">
        <TypingHeading />
        <p className="text-lg md:text-xl italic mb-8 drop-shadow-md">
          Together, we stand against cancer with courage, compassion and timely care.
        </p>
        <Link to="/camps" className="inline-block bg-pink-500 hover:bg-pink-600 px-8 py-3 rounded-full font-semibold shadow-lg transition-transform hover:scale-105">
          Find a screening camp
        </Link>
      </div>

      <svg className="absolute bottom-0 w-full h-16 sm:h-24" viewBox="0 0 1200 120" preserveAspectRatio="none" aria-hidden="true">
        <path
          fill="#fce7f3"
          d="M0 120V70c150-40 300-40 450-10s300 30 450 0 220-30 300-10v70Z"
        />
      </svg>
    </header>
  )
}