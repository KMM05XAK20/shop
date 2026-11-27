import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api'
import { formatRub, parseRub, VAT_OPTIONS } from '../format'

const emptyItem = () => ({ name: '', price: '', quantity: 1, vat: 'none' })

export default function NewOrderPage() {
  const navigate = useNavigate()
  const [products, setProducts] = useState([])
  const [customer, setCustomer] = useState({ full_name: '', email: '', phone: '' })
  const [items, setItems] = useState([emptyItem()])
  const [comment, setComment] = useState('')
  const [sendNow, setSendNow] = useState(true)
  const [error, setError] = useState(null)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    api.listProducts()
      .then((ps) => setProducts(ps.filter((p) => p.is_active)))
      .catch(() => {})
  }, [])

  const setCust = (patch) => setCustomer((c) => ({ ...c, ...patch }))
  const setItem = (i, patch) =>
    setItems((its) => its.map((it, j) => (j === i ? { ...it, ...patch } : it)))
  const removeItem = (i) => setItems((its) => its.filter((_, j) => j !== i))

  function pickProduct(i, id) {
    const p = products.find((p) => p.id === Number(id))
    if (p) setItem(i, { name: p.name, price: String(p.price / 100), vat: p.vat })
  }

  const total = items.reduce(
    (s, it) => s + (parseRub(it.price) ?? 0) * (Number(it.quantity) || 0),
    0,
  )

  async function submit(e) {
    e.preventDefault()
    setError(null)

    const payloadItems = []
    for (const it of items) {
      const price = parseRub(it.price)
      if (!it.name.trim() || price === null) {
        setError('Заполни название и цену у всех позиций')
        return
      }
      payloadItems.push({
        name: it.name.trim(),
        price,
        quantity: Number(it.quantity) || 1,
        vat: it.vat,
      })
    }

    setSaving(true)
    try {
      const order = await api.addOrder({
        customer: {
          full_name: customer.full_name.trim(),
          email: customer.email.trim(),
          phone: customer.phone.trim() || null,
        },
        items: payloadItems,
        comment: comment.trim() || null,
      })

      let flash = { type: 'success', text: `Заказ №${order.id} создан` }
      if (sendNow) {
        try {
          await api.sendInvoice(order.id)
          flash.text += `, счёт отправлен на ${order.customer.email}`
        } catch (e2) {
          flash = { type: 'error', text: `Заказ №${order.id} создан, но письмо не ушло: ${e2.message}` }
        }
      }
      navigate('/admin', { state: { flash } })
    } catch (e) {
      setError(e.message)
      setSaving(false)
    }
  }

  return (
    <form onSubmit={submit}>
      <h1>Новый заказ</h1>

      <div className="card">
        <h3>Клиент</h3>
        <div className="form-grid">
          <label>ФИО
            <input value={customer.full_name} onChange={(e) => setCust({ full_name: e.target.value })} required />
          </label>
          <label>Email
            <input type="email" value={customer.email} onChange={(e) => setCust({ email: e.target.value })} required />
          </label>
          <label>Телефон (необязательно)
            <input value={customer.phone} onChange={(e) => setCust({ phone: e.target.value })} />
          </label>
        </div>
      </div>

      <div className="card">
        <h3>Позиции</h3>
        {items.map((it, i) => (
          <div className="item-row" key={i}>
            <select value="" onChange={(e) => pickProduct(i, e.target.value)}>
              <option value="">Из каталога…</option>
              {products.map((p) => (
                <option key={p.id} value={p.id}>{p.name}</option>
              ))}
            </select>
            <input
              placeholder="Название"
              value={it.name}
              onChange={(e) => setItem(i, { name: e.target.value })}
            />
            <input
              placeholder="Цена, ₽"
              inputMode="decimal"
              value={it.price}
              onChange={(e) => setItem(i, { price: e.target.value })}
            />
            <input
              type="number"
              min="1"
              value={it.quantity}
              onChange={(e) => setItem(i, { quantity: e.target.value })}
            />
            <select value={it.vat} onChange={(e) => setItem(i, { vat: e.target.value })}>
              {VAT_OPTIONS.map((v) => (
                <option key={v.value} value={v.value}>{v.label}</option>
              ))}
            </select>
            <button type="button" className="danger" onClick={() => removeItem(i)} disabled={items.length === 1}>
              ✕
            </button>
          </div>
        ))}
        <button type="button" onClick={() => setItems((its) => [...its, emptyItem()])}>
          + Позиция
        </button>
        <p className="total">Итого: {formatRub(total)}</p>
      </div>

      <div className="card">
        <label>Комментарий (виден только тебе)
          <textarea rows={2} value={comment} onChange={(e) => setComment(e.target.value)} />
        </label>
      </div>

      <label className="checkbox">
        <input type="checkbox" checked={sendNow} onChange={(e) => setSendNow(e.target.checked)} />
        Сразу отправить счёт клиенту на почту
      </label>

      {error && <p className="error">{error}</p>}

      <p>
        <button className="btn" disabled={saving}>
          {saving ? 'Создаём…' : 'Создать заказ'}
        </button>
      </p>
    </form>
  )
}