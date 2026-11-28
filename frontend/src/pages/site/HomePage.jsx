import { Link } from 'react-router-dom'
import { company } from '../../company'
import Layout from '../../components/Layout'

// Тексты — правь под себя. Не пиши того, что не можешь подтвердить документами.
const CATEGORIES = [
  { title: 'Ортопедические стельки', text: 'Готовые и индивидуальные стельки для повседневной носки и спорта.' },
  { title: 'Корсеты и бандажи', text: 'Изделия для поддержки позвоночника и суставов.' },
  { title: 'Ортопедическая обувь', text: 'Обувь для взрослых и детей, в том числе по индивидуальным меркам.' },
  { title: 'Средства реабилитации', text: 'Технические средства для восстановления и ухода.' },
]

const FEATURES = [
  { title: 'Помощь с подбором', text: 'Подскажем модель и размер, ответим на вопросы до покупки.' },
  { title: 'Документы на товар', text: '[Регистрационные удостоверения / сертификаты — если есть, укажи.]' },
  { title: 'Доставка', text: '[По Москве и по России — укажи способы.]' },
  { title: 'Безопасная оплата', text: 'Оплата картой на странице банка, чек приходит на почту.' },
]

const FAQ = [
  ['Как оформить заказ?', 'Позвоните или напишите нам — мы подберём изделие и пришлём счёт на оплату на вашу почту.'],
  ['Как оплатить?', 'Банковской картой по ссылке из счёта. Оплата проходит на защищённой странице банка.'],
  ['Можно ли вернуть товар?', 'Да, в соответствии с Законом о защите прав потребителей. Подробности — на странице «Доставка и возврат».'],
  ['Сколько действует ссылка на оплату?', 'Срок указан в письме. Если ссылка истекла — напишите нам, пришлём новую.'],
]

export default function HomePage() {
  const c = company
  const tel = c.phone.replace(/[^\d+]/g, '')
  return (
    <Layout>
      <section className="hero">
        <h1>{c.brand}</h1>
        <p className="lead">{c.tagline}</p>
        <div className="hero-actions">
          <Link className="btn" to="/catalog">Смотреть каталог</Link>
          <a className="btn btn-outline" href={`tel:${tel}`}>{c.phone}</a>
        </div>
      </section>

      <section className="section">
        <h2>Что мы предлагаем</h2>
        <div className="grid-4">
          {CATEGORIES.map((x) => (
            <Link to="/catalog" className="card tile" key={x.title}>
              <h3>{x.title}</h3>
              <p>{x.text}</p>
            </Link>
          ))}
        </div>
      </section>

      <section className="section">
        <h2>Почему мы</h2>
        <div className="grid-4">
          {FEATURES.map((x) => (
            <div className="feature" key={x.title}>
              <h3>{x.title}</h3>
              <p>{x.text}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="section">
        <h2>Как сделать заказ</h2>
        <ol className="steps-grid">
          <li><b>Свяжитесь с нами</b><span>по телефону или почте</span></li>
          <li><b>Получите счёт</b><span>на email со ссылкой на оплату</span></li>
          <li><b>Оплатите картой</b><span>на защищённой странице банка</span></li>
          <li><b>Получите заказ</b><span>доставкой или самовывозом</span></li>
        </ol>
      </section>

      <section className="section">
        <h2>Частые вопросы</h2>
        {FAQ.map(([q, a]) => (
          <details className="faq" key={q}>
            <summary>{q}</summary>
            <p>{a}</p>
          </details>
        ))}
      </section>

      <section className="section card cta">
        <div>
          <h2>Нужна помощь с выбором?</h2>
          <p className="muted">{c.workHours}</p>
        </div>
        <div className="cta-contacts">
          <a href={`tel:${tel}`}>{c.phone}</a>
          <a href={`mailto:${c.email}`}>{c.email}</a>
        </div>
      </section>
    </Layout>
  )
}