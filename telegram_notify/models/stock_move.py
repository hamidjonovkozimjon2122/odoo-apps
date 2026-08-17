from odoo import models


class StockMove(models.Model):
    _inherit = "stock.move"

    def _action_done(self, cancel_backorder=False):
        res = super()._action_done(cancel_backorder=cancel_backorder)
        try:
            templates = self.mapped("product_id.product_tmpl_id").filtered(
                "tg_low_stock_alert"
            )
            if templates:
                # qty_available is recomputed from the fresh quants
                templates.invalidate_recordset(["qty_available"])
                templates._tg_check_low_stock()
        except Exception:
            # A notification must never break a stock operation.
            pass
        return res
