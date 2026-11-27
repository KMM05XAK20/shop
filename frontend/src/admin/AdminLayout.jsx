import { Navigate, NavLink, Outlet, useNavigate } from 'react-router-dom'
import { clearAdminToken, getAdminToken } from '../api'
import { company } from '../company'

export default function AdminLayout() {
  const navigate = useNavigate()

  if (!getAdminToken()) return <Navigate to="/admin/login" replace />

  function logout() {
    clearAdminToken()
    navigate('/admin/login')
  }

  return (
    <div className="admin">
      <nav className="admin-nav">
        <span className="brand">{company.brand}</span>
        <NavLink to="/admin" end>Заказы</NavLink>
        <NavLink to="/admin/orders/new">Новый заказ</NavLink>
        <NavLink to="/admin/products">Товары</NavLink>
        <button className="link" onClick={logout}>Выйти</button>
      </nav>
      <main className="admin-main">
        <Outlet />
      </main>
    </div>
  )
}