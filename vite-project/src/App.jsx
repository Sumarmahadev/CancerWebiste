import { useEffect } from 'react'
import { Route, Routes, useLocation } from 'react-router-dom'
import Navbar from './components/Navbar.jsx'
import Home from './pages/Home.jsx'
import Login from './pages/Login.jsx'
import Register from './pages/Register.jsx'
import Account from './pages/Account.jsx'
import ForgotPassword from './pages/ForgotPassword.jsx'
import ResetPassword from './pages/ResetPassword.jsx'
import Camps from './pages/Camps.jsx'
import MyBookings from './pages/MyBookings.jsx'
import Organiser from './pages/Organiser.jsx'
import Schemes from './pages/Schemes.jsx'
import Donate from './pages/Donate.jsx'
import RequestBlood from './pages/RequestBlood.jsx'
import Helper from './pages/Helper.jsx'
import Care from './pages/Care.jsx'
import Stats from './pages/Stats.jsx'

export default function App() {
  const { pathname } = useLocation()
  useEffect(() => { if (!window.location.hash) window.scrollTo(0, 0) }, [pathname])

  return (
    <>
      <Navbar />
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/camps" element={<Camps />} />
        <Route path="/bookings" element={<MyBookings />} />
        <Route path="/organiser" element={<Organiser />} />
        <Route path="/schemes" element={<Schemes />} />
        <Route path="/donate" element={<Donate />} />
        <Route path="/request-blood" element={<RequestBlood />} />
        <Route path="/help" element={<Helper />} />
        <Route path="/care" element={<Care />} />
        <Route path="/stats" element={<Stats />} />
        <Route path="/account" element={<Account />} />
        <Route path="/forgot-password" element={<ForgotPassword />} />
        <Route path="/reset-password" element={<ResetPassword />} />
        <Route path="*" element={<Home />} />
      </Routes>
    </>
  )
}