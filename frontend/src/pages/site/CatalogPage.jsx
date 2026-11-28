import { useEffect, useState } from 'react'
import { api } from '../../api'
import { company } from '../../company'
import { formatRub } from '../../format'
import Layout from '../../components/Layout'

export default function CatalogPage() {
  const [items, setItems] = useState(null)
  const [error, setError] = useState(false)

  useEffect(() => {
    api.getCatalog().then(setItems).catch(() => setError(true))
  }, [])

  return (
    <Layout>
      <h1>Каталог</h1>
      <p className="muted">
        Цены указаны в рублях. Чтобы оформить заказ, свяжитесь с нами: {company.phone},{' '}
        {company.email} — мы пришлём счёт на оплату на вашу почту.
      </p>

      {error && <p className="error">Не удалось загрузить каталог</p>}
      {!items && !error && <p>Загрузка…</p>}
      {items?.length === 0 && <p className="muted">Каталог пополняется</p>}

      {items?.length > 0 && (
        <div className="catalog">
          {items.map((p) => (
            <div className="card product" key={p.id}>
              <h3>{p.name}</h3>
              {p.description && <p>{p.description}</p>}
              <div className="product-footer">
                <span className="price">{formatRub(p.price)}</span>
                <span className="muted">Арт. {p.sku}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </Layout>
  )
}