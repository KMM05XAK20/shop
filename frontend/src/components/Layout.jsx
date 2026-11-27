import { Link } from 'react-router-dom'
import { company } from '../company'

export default function Layout({ children }) {
  return (
    <div className="page">
      <header className="header">
        <Link to="/" className="brand">{company.brand}</Link>
      </header>

      <main className="main">{children}</main>

      <footer className="footer">
        <div>{company.legalName}</div>
        <div>ИНН {company.inn} · ОГРН {company.ogrn}</div>
        <div>{company.address}</div>
        <div>{company.phone} · {company.email}</div>
      </footer>
    </div>
  )
}