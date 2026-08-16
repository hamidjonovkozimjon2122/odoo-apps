import logging

import requests

from odoo import api, models

_logger = logging.getLogger(__name__)

TG_API = "https://api.telegram.org/bot%s/sendMessage"


class _SafeDict(dict):
    """format_map helper: unknown placeholders render as empty string."""

    def __missing__(self, key):
        return ""


class TelegramNotifyService(models.AbstractModel):
    _name = "telegram.notify.service"
    _description = "Telegram Notification Service"

    # ---- config helpers -------------------------------------------------
    @api.model
    def _tg_param(self, key, default=""):
        return (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param("telegram_notify." + key, default)
        )

    @api.model
    def _tg_bool(self, key):
        return self._tg_param(key, "False") in ("True", "1", "true")

    @api.model
    def _tg_ready(self):
        return bool(
            self._tg_bool("enabled")
            and self._tg_param("bot_token")
            and self._tg_param("default_chat_id")
        )

    # ---- rendering ------------------------------------------------------
    @api.model
    def _tg_render(self, template, values):
        try:
            return (template or "").format_map(_SafeDict(values))
        except Exception:
            _logger.exception("Telegram template render error")
            return template or ""

    @api.model
    def _tg_record_url(self, record):
        base = (
            self.env["ir.config_parameter"].sudo().get_param("web.base.url") or ""
        )
        if not record or not base:
            return base
        return "%s/web#id=%s&model=%s&view_type=form" % (
            base,
            record.id,
            record._name,
        )

    # ---- sending --------------------------------------------------------
    @api.model
    def _send_telegram_raw(self, token, chat_id, text):
        if not token or not chat_id:
            return False
        try:
            resp = requests.post(
                TG_API % token,
                json={
                    "chat_id": chat_id,
                    "text": text,
                    "parse_mode": "HTML",
                    "disable_web_page_preview": True,
                },
                timeout=10,
            )
            if resp.status_code != 200:
                _logger.warning(
                    "Telegram send failed: %s %s",
                    resp.status_code,
                    (resp.text or "")[:200],
                )
                return False
        except Exception:
            _logger.exception("Telegram send error")
            return False
        return True

    @api.model
    def _send_telegram(self, text, chat_id=None):
        token = self._tg_param("bot_token")
        chat = chat_id or self._tg_param("default_chat_id")
        return self._send_telegram_raw(token, chat, text)
