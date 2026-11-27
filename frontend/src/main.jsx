import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import './index.css'
import Layout from './components/Layout'
import PayPage from './pages/PayPage'
import PayResultPage from './pages/PayResultPage'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route path="/pay/:token" element={<PayPage />} />
        <Route path="/pay/:token/result" element={<PayResultPage />} />
        <Route path="*" element={<Layout><p>Сайт в разработке</p></Layout>} />
      </Routes>
    </BrowserRouter>
  </StrictMode>,
)