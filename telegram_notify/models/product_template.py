import html

from odoo import api, fields, models

DEFAULT_TMPL = (
    "⚠️ <b>Kam qoldi — {product}</b>\n"
    "\U0001F516 Kod: {code}\n"
    "\U0001F4C9 Hozirgi zaxira: <b>{qty} {uom}</b>  (minimum: {min})\n"
    "\U0001F3F7 Kategoriya: {category}\n"
    "\U0001F4B0 Narx: {price}\n"
    '\U0001F517 <a href="{link}">Odoo\'da ochish</a>'
)


def _e(value):
    return html.escape(str(value or ""))


def _num(value):
    try:
        f = float(value or 0)
        pattern = "{:,.0f}" if f == int(f) else "{:,.2f}"
        return pattern.format(f).replace(",", " ")
    except Exception:
        return str(value or 0)


class ProductTemplate(models.Model):
    _inherit = "product.template"

    tg_low_stock_alert = fields.Boolean(
        string="Low-stock Telegram alert",
        help="Send a Telegram message when this product's on-hand quantity "
        "drops to or below the minimum below.",
    )
    tg_min_qty = fields.Float(
        string="Minimum quantity",
        digits="Product Unit of Measure",
    )
    tg_low_stock_notified = fields.Boolean(
        string="Low-stock already alerted",
        copy=False,
        help="Technical: avoids repeated alerts until stock recovers.",
    )

    @api.model
    def _tg_cron_check_low_stock(self):
        self.search([("tg_low_stock_alert", "=", True)])._tg_check_low_stock()

    def _tg_check_low_stock(self):
        svc = self.env["telegram.notify.service"]
        if not svc._tg_ready() or not svc._tg_bool("on_low_stock"):
            return
        for tmpl in self:
            if not tmpl.tg_low_stock_alert:
                continue
            below = tmpl.qty_available <= tmpl.tg_min_qty
            if below and not tmpl.tg_low_stock_notified:
                tmpl._tg_send_low_stock()
                tmpl.tg_low_stock_notified = True
            elif not below and tmpl.tg_low_stock_notified:
                tmpl.tg_low_stock_notified = False

    def _tg_send_low_stock(self):
        self.ensure_one()
        svc = self.env["telegram.notify.service"]
        tmpl = svc._tg_param("tmpl_low_stock") or DEFAULT_TMPL
        currency = self.currency_id.name if self.currency_id else ""
        values = {
            "product": _e(self.display_name),
            "code": _e(self.default_code or "—"),
            "qty": _e(_num(self.qty_available)),
            "uom": _e(self.uom_id.name if self.uom_id else ""),
            "min": _e(_num(self.tg_min_qty)),
            "category": _e(self.categ_id.display_name if self.categ_id else ""),
            "price": _e((_num(self.list_price) + " " + currency).strip()),
            "link": svc._tg_record_url(self),
        }
        chat = svc._tg_param("low_stock_chat_id") or None
        svc._send_telegram(svc._tg_render(tmpl, values), chat_id=chat)
