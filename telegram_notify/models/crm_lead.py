import html

from odoo import api, models

DEFAULT_TMPL = (
    "✨ <b>Yangi lid</b>\n"
    "{name}\n"
    "\U0001F464 {contact}\n"
    "\U0001F4DE {phone}\n"
    "\U0001F4B0 {revenue} {currency}\n"
    '\U0001F517 <a href="{link}">Open in Odoo</a>'
)


def _e(value):
    return html.escape(str(value or ""))


def _money(value):
    try:
        return "{:,.0f}".format(float(value or 0)).replace(",", " ")
    except Exception:
        return str(value or 0)


class CrmLead(models.Model):
    _inherit = "crm.lead"

    @api.model_create_multi
    def create(self, vals_list):
        leads = super().create(vals_list)
        svc = self.env["telegram.notify.service"]
        if svc._tg_ready() and svc._tg_bool("on_crm_lead"):
            for lead in leads:
                lead._tg_notify_lead()
        return leads

    def _tg_notify_lead(self):
        self.ensure_one()
        svc = self.env["telegram.notify.service"]
        tmpl = svc._tg_param("tmpl_crm") or DEFAULT_TMPL
        values = {
            "name": _e(self.name),
            "contact": _e(self.contact_name or self.partner_id.display_name or ""),
            "phone": _e(self.phone or self.mobile or ""),
            "email": _e(self.email_from or ""),
            "revenue": _e(_money(self.expected_revenue)),
            "currency": _e(self.company_currency.name if self.company_currency else ""),
            "salesperson": _e(self.user_id.name),
            "link": svc._tg_record_url(self),
        }
        svc._send_telegram(svc._tg_render(tmpl, values))
