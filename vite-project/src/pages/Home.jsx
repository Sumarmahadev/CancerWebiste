import Hero from '../components/Hero.jsx'
import About from '../components/About.jsx'
import Quotes from '../components/Quotes.jsx'
import Contact from '../components/Contact.jsx'
import Footer from '../components/Footer.jsx'

export default function Home() {
  return (
    <div className="text-center">
      <Hero />
      <About />
      <Quotes />
      <Contact />
      <Footer />
    </div>
  )
}