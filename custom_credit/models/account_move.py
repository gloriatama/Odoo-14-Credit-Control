from odoo import api, models, _
from odoo.exceptions import UserError

class AccountMove(models.Model):
    _inherit = 'account.move'

    def action_post(self):
        for move in self:
            if move.move_type == 'out_invoice' and move.invoice_origin:
                partner = move.partner_id.commercial_partner_id

                if partner.credit_limit and partner.credit > partner.credit_limit:
                    raise UserError(_(
                        'Credit Limit Customer Sudah Mencapai Batas Maksimal. \n'
                    ))

        return super().action_post()