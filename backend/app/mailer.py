from email.headerregistry import Address
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

import aiosmtplib
from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.config import settings
from app.models import Order

MSK = ZoneInfo("Europe/Moscow")

_env = Environment(
    loader=FileSystemLoader(Path(__file__).parent / "templates"),
    autoescape=select_autoescape(["html"]),  # .txt не экранируется
)


def rub(kopecks: int) -> str:
    s = f"{kopecks / 100:,.2f}".replace(",", "\u00a0").replace(".", ",")
    return f"{s}\u00a0₽"


def build_invoice(order: Order) -> EmailMessage:
    """order.items и order.customer должны быть загружены."""
    ctx = {
        "brand": settings.brand_name,
        "order": order,
        "items": [
            {"name": it.name, "quantity": it.quantity, "sum": rub(it.price * it.quantity)}
            for it in order.items
        ],
        "total": rub(order.total),
        "pay_url": f"{settings.public_base_url}/pay/{order.public_token}",
        "site_url": settings.public_base_url,
        "site_domain": urlparse(settings.public_base_url).netloc,
        "expires": order.expires_at.astimezone(MSK).strftime("%d.%m.%Y %H:%M") if order.expires_at else None,
        "company": {
            "legal_name": settings.company_legal_name,
            "inn": settings.company_inn,
            "ogrn": settings.company_ogrn,
            "phone": settings.company_phone,
        },
        "reply_to": settings.mail_reply_to,
    }

    msg = EmailMessage()
    msg["Subject"] = f"Счёт на оплату заказа №{order.id} — {settings.brand_name}"
    msg["From"] = Address(display_name=settings.brand_name, addr_spec=settings.mail_from)
    msg["To"] = Address(display_name=order.customer.full_name, addr_spec=order.customer.email)
    if settings.mail_reply_to:
        msg["Reply-To"] = settings.mail_reply_to
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=settings.mail_from.split("@")[-1])

    msg.set_content(_env.get_template("invoice.txt").render(ctx))
    msg.add_alternative(_env.get_template("invoice.html").render(ctx), subtype="html")
    return msg


async def send_email(msg: EmailMessage) -> None:
    await aiosmtplib.send(
        msg,
        hostname=settings.smtp_host,
        port=settings.smtp_port,
        username=settings.smtp_user or None,
        password=settings.smtp_password or None,
        use_tls=settings.smtp_security == "ssl",
        start_tls=settings.smtp_security == "starttls",
        timeout=20,
    )


async def send_invoice(order: Order) -> None:
    await send_email(build_invoice(order))