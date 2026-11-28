import { useEffect, useState } from 'react'
import { api } from '../api'
import { formatRub, parseRub, VAT_OPTIONS } from '../format'

const emptyForm = { sku: '', name: '', description: '', price: '', vat: 'none' }
const vatLabel = (v) => VAT_OPTIONS.find((o) => o.value === v)?.label ?? v

export default function ProductsPage() {
  const [products, setProducts] = useState(null)
  const [form, setForm] = useState(emptyForm)
  const [error, setError] = useState(null)

  useEffect(() => {
    api.listProducts().then(setProducts).catch((e) => setError(e.message))
  }, [])

  async function add(e) {
    e.preventDefault()
    setError(null)
    const price = parseRub(form.price)
    if (price === null) {
      setError('Неверная цена')
      return
    }
    try {
      const p = await api.addProduct({
        sku: form.sku.trim(),
        name: form.name.trim(),
        description: form.description.trim() || null,
        price,
        vat: form.vat,
      })
      setProducts((ps) => [...ps, p])
      setForm(emptyForm)
    } catch (e) {
      setError(e.message)
    }
  }

  async function toggle(p) {
    try {
      const u = await api.updateProduct(p.id, { is_active: !p.is_active })
      setProducts((ps) => ps.map((x) => (x.id === u.id ? u : x)))
    } catch (e) {
      setError(e.message)
    }
  }

  return (
    <>
      <h1>Товары</h1>

      <form className="card" onSubmit={add}>
        <h3>Добавить товар</h3>
        <div className="form-grid">
          <label>Артикул
            <input value={form.sku} onChange={(e) => setForm({ ...form, sku: e.target.value })} required />
          </label>
          <label>Название
            <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
          </label>
          <label>Цена, ₽
            <input inputMode="decimal" value={form.price} onChange={(e) => setForm({ ...form, price: e.target.value })} required />
          </label>
          <label>НДС
            <select value={form.vat} onChange={(e) => setForm({ ...form, vat: e.target.value })}>
              {VAT_OPTIONS.map((v) => <option key={v.value} value={v.value}>{v.label}</option>)}
            </select>
          </label>
        </div>
        <label style={{ marginTop: 12 }}>Описание (видно на сайте)
          <textarea rows={3} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
        </label>
        <p><button className="btn">Добавить</button></p>
      </form>

      {error && <p className="error">{error}</p>}

      {!products ? (
        <p>Загрузка…</p>
      ) : (
        <div className="table-wrap">
          <table className="items admin-table">
            <thead>
              <tr><th>Артикул</th><th>Название</th><th>Цена</th><th>НДС</th><th>На сайте</th></tr>
            </thead>
            <tbody>
              {products.map((p) => (
                <tr key={p.id} className={p.is_active ? '' : 'inactive'}>
                  <td>{p.sku}</td>
                  <td>
                    {p.name}
                    {p.description && <div className="muted">{p.description}</div>}
                  </td>
                  <td>{formatRub(p.price)}</td>
                  <td>{vatLabel(p.vat)}</td>
                  <td>
                    <button onClick={() => toggle(p)}>{p.is_active ? 'Скрыть' : 'Показать'}</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  )
}