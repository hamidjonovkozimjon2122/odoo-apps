import html

from odoo import api, models

DEFAULT_TMPL = (
    "\U0001F6D2 <b>{title}</b>\n"
    "№ {name}\n"
    "\U0001F464 {customer}\n"
    "\U0001F4B0 {total} {currency}\n"
    "\U0001F454 {salesperson}\n"
    '\U0001F517 <a href="{link}">Open in Odoo</a>'
)


def _e(value):
    return html.escape(str(value or ""))


def _money(value):
    try:
        return "{:,.0f}".format(float(value or 0)).replace(",", " ")
    except Exception:
        return str(value or 0)


class SaleOrder(models.Model):
    _inherit = "sale.order"

    @api.model_create_multi
    def create(self, vals_list):
        orders = super().create(vals_list)
        svc = self.env["telegram.notify.service"]
        if svc._tg_ready() and svc._tg_bool("on_sale_create"):
            for order in orders:
                order._tg_notify_sale("create")
        return orders

    def action_confirm(self):
        res = super().action_confirm()
        svc = self.env["telegram.notify.service"]
        if svc._tg_ready() and svc._tg_bool("on_sale_confirm"):
            for order in self:
                order._tg_notify_sale("confirm")
        return res

    def _tg_notify_sale(self, event):
        self.ensure_one()
        svc = self.env["telegram.notify.service"]
        tmpl = svc._tg_param("tmpl_sale") or DEFAULT_TMPL
        title = "Yangi buyurtma" if event == "create" else "Buyurtma tasdiqlandi"
        values = {
            "title": _e(title),
            "name": _e(self.name),
            "customer": _e(self.partner_id.display_name),
            "total": _e(_money(self.amount_total)),
            "currency": _e(self.currency_id.name),
            "salesperson": _e(self.user_id.name),
            "date": _e(
                self.date_order and self.date_order.strftime("%Y-%m-%d %H:%M") or ""
            ),
            "link": svc._tg_record_url(self),
        }
        svc._send_telegram(svc._tg_render(tmpl, values))
