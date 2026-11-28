import { StrictMode, useEffect } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Route, Routes, useLocation } from 'react-router-dom'
import './index.css'

import PayPage from './pages/PayPage'
import PayResultPage from './pages/PayResultPage'

import HomePage from './pages/site/HomePage'
import CatalogPage from './pages/site/CatalogPage'
import PaymentInfoPage from './pages/site/PaymentInfoPage'
import DeliveryPage from './pages/site/DeliveryPage'
import ContactsPage from './pages/site/ContactsPage'
import OfferPage from './pages/site/OfferPage'
import PrivacyPage from './pages/site/PrivacyPage'
import NotFoundPage from './pages/site/NotFoundPage'

import AdminLayout from './admin/AdminLayout'
import LoginPage from './admin/LoginPage'
import OrdersPage from './admin/OrdersPage'
import NewOrderPage from './admin/NewOrderPage'
import ProductsPage from './admin/ProductsPage'

function ScrollToTop() {
  const { pathname } = useLocation()
  useEffect(() => {
    window.scrollTo(0, 0)
  }, [pathname])
  return null
}

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <ScrollToTop />
      <Routes>
        {/* витрина */}
        <Route path="/" element={<HomePage />} />
        <Route path="/catalog" element={<CatalogPage />} />
        <Route path="/payment" element={<PaymentInfoPage />} />
        <Route path="/delivery" element={<DeliveryPage />} />
        <Route path="/contacts" element={<ContactsPage />} />
        <Route path="/offer" element={<OfferPage />} />
        <Route path="/privacy" element={<PrivacyPage />} />

        {/* оплата */}
        <Route path="/pay/:token" element={<PayPage />} />
        <Route path="/pay/:token/result" element={<PayResultPage />} />

        {/* админка */}
        <Route path="/admin/login" element={<LoginPage />} />
        <Route path="/admin" element={<AdminLayout />}>
          <Route index element={<OrdersPage />} />
          <Route path="orders/new" element={<NewOrderPage />} />
          <Route path="products" element={<ProductsPage />} />
        </Route>

        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </BrowserRouter>
  </StrictMode>,
)