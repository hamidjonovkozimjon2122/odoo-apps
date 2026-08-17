from odoo import _, fields, models
from odoo.exceptions import UserError


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    tg_enabled = fields.Boolean(
        string="Enable Telegram Notifications",
        config_parameter="telegram_notify.enabled",
    )
    tg_bot_token = fields.Char(
        string="Bot Token",
        config_parameter="telegram_notify.bot_token",
    )
    tg_default_chat_id = fields.Char(
        string="Default Chat ID",
        config_parameter="telegram_notify.default_chat_id",
    )
    tg_on_sale_create = fields.Boolean(
        string="Notify on new Sale Order",
        config_parameter="telegram_notify.on_sale_create",
    )
    tg_on_sale_confirm = fields.Boolean(
        string="Notify on Sale Order confirmed",
        config_parameter="telegram_notify.on_sale_confirm",
    )
    tg_on_crm_lead = fields.Boolean(
        string="Notify on new CRM Lead/Opportunity",
        config_parameter="telegram_notify.on_crm_lead",
    )
    tg_on_low_stock = fields.Boolean(
        string="Notify on low stock",
        config_parameter="telegram_notify.on_low_stock",
    )
    tg_low_stock_chat_id = fields.Char(
        string="Low-stock Chat ID (optional)",
        config_parameter="telegram_notify.low_stock_chat_id",
    )
    # Text fields cannot use config_parameter, so we persist them by hand.
    tg_tmpl_sale = fields.Text(string="Sale Order message template")
    tg_tmpl_crm = fields.Text(string="CRM Lead message template")
    tg_tmpl_low_stock = fields.Text(string="Low-stock message template")

    def get_values(self):
        res = super().get_values()
        icp = self.env["ir.config_parameter"].sudo()
        res.update(
            tg_tmpl_sale=icp.get_param("telegram_notify.tmpl_sale", ""),
            tg_tmpl_crm=icp.get_param("telegram_notify.tmpl_crm", ""),
            tg_tmpl_low_stock=icp.get_param("telegram_notify.tmpl_low_stock", ""),
        )
        return res

    def set_values(self):
        super().set_values()
        icp = self.env["ir.config_parameter"].sudo()
        icp.set_param("telegram_notify.tmpl_sale", self.tg_tmpl_sale or "")
        icp.set_param("telegram_notify.tmpl_crm", self.tg_tmpl_crm or "")
        icp.set_param(
            "telegram_notify.tmpl_low_stock", self.tg_tmpl_low_stock or ""
        )

    def action_tg_test(self):
        self.ensure_one()
        if not self.tg_bot_token or not self.tg_default_chat_id:
            raise UserError(
                _("Please fill in the Bot Token and Default Chat ID first.")
            )
        ok = self.env["telegram.notify.service"]._send_telegram_raw(
            self.tg_bot_token,
            self.tg_default_chat_id,
            "✅ <b>Test OK</b>\nTelegram Business Notifications is configured "
            "correctly. \U0001F44D",
        )
        if not ok:
            raise UserError(
                _(
                    "Could not send the test message. Check the Bot Token and "
                    "Chat ID, and make sure the bot can post to that chat."
                )
            )
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Telegram"),
                "message": _("Test message sent — check your Telegram chat."),
                "type": "success",
                "sticky": False,
            },
        }
