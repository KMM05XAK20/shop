import { Link, NavLink } from 'react-router-dom'
import { company } from '../company'

const NAV = [
  ['/catalog', 'Каталог'],
  ['/payment', 'Оплата'],
  ['/delivery', 'Доставка и возврат'],
  ['/contacts', 'Контакты'],
]

export default function Layout({ children }) {
  return (
    <div className="page">
      <header className="header">
        <div className="header-inner">
          <Link to="/" className="brand">{company.brand}</Link>
          <nav className="site-nav">
            {NAV.map(([to, label]) => (
              <NavLink key={to} to={to}>{label}</NavLink>
            ))}
          </nav>
        </div>
      </header>

      <main className="main">{children}</main>

      <footer className="footer">
        <div className="footer-links">
          <Link to="/offer">Публичная оферта</Link>
          <Link to="/privacy">Политика обработки персональных данных</Link>
        </div>
        <div>{company.shortName}</div>
        <div>ИНН {company.inn} · ОГРН {company.ogrn}</div>
        <div>{company.legalAddress}</div>
        <div>
          {company.phone} · <a href={`mailto:${company.email}`}>{company.email}</a>
        </div>
      </footer>
    </div>
  )
}