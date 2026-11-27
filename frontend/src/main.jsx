import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import './index.css'
import Layout from './components/Layout'
import PayPage from './pages/PayPage'
import PayResultPage from './pages/PayResultPage'
import AdminLayout from './admin/AdminLayout'
import LoginPage from './admin/LoginPage'
import OrdersPage from './admin/OrdersPage'
import NewOrderPage from './admin/NewOrderPage'
import ProductsPage from './admin/ProductsPage'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route path="/pay/:token" element={<PayPage />} />
        <Route path="/pay/:token/result" element={<PayResultPage />} />

        <Route path="/admin/login" element={<LoginPage />} />
        <Route path="/admin" element={<AdminLayout />}>
          <Route index element={<OrdersPage />} />
          <Route path="orders/new" element={<NewOrderPage />} />
          <Route path="products" element={<ProductsPage />} />
        </Route>

        {/* витрина — шаг 7 */}
        <Route path="*" element={<Layout><p>Сайт в разработке</p></Layout>} />
      </Routes>
    </BrowserRouter>
  </StrictMode>,
)