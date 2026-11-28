import { company } from '../../company'
import Layout from '../../components/Layout'

export default function ContactsPage() {
  const c = company
  const rows = [
    ['Полное наименование', c.legalName],
    ['ИНН', c.inn],
    ['КПП', c.kpp],
    ['ОГРН', c.ogrn],
    ['Юридический адрес', c.legalAddress],
    ['Расчётный счёт', c.bank.account],
    ['Банк', c.bank.name],
    ['БИК', c.bank.bik],
    ['Корр. счёт', c.bank.corrAccount],
  ]

  return (
    <Layout>
      <h1>Контакты</h1>

      <div className="card">
        <p><b>Телефон:</b> <a href={`tel:${c.phone.replace(/[^\d+]/g, '')}`}>{c.phone}</a></p>
        <p><b>Email:</b> <a href={`mailto:${c.email}`}>{c.email}</a></p>
        <p><b>Режим работы:</b> {c.workHours}</p>
        <p><b>Адрес:</b> {c.address}</p>
      </div>

      <h2>Реквизиты</h2>
      <table className="requisites">
        <tbody>
          {rows.map(([k, v]) => (
            <tr key={k}><td>{k}</td><td>{v}</td></tr>
          ))}
        </tbody>
      </table>
    </Layout>
  )
}