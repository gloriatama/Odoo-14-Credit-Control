from vobject import readOne

from odoo import models, _, fields
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    credit_state = fields.Selection([
        ('ok', 'OK'),
        ('to_approve', 'Waiting Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ],default='ok', tracking=True)

    credit_approved_by = fields.Many2one('res.users',string='Approved By', readonly=True)
    credit_approved_date = fields.Datetime(string='Approved Date', readonly=True)
    credit_approval_note = fields.Text(string='Credit Approval Notes', tracking=True)

    # Credit Check Function
    def _is_credit_limit_exceeded(self):
        self.ensure_one()
        partner = self.partner_id
        if not partner.credit_limit:
            return False
        return (partner.credit + self.amount_total) > partner.credit_limit

    # Override Confirm
    def action_confirm(self):
        for order in self:
            if(
                order._is_credit_limit_exceeded()
                and order.credit_state not in ('approved')
            ):
                order.credit_state = 'to_approve'
                return False
        return super().action_confirm()

    # Approval Actions
    def action_credit_approve(self):
        self.ensure_one()

        user = self.env.user

        is_admin = user.has_group('base.group_system')
        is_credit_approver = user.has_group('custom_credit.group_credit_approver')

        if not is_admin and not is_credit_approver:
            raise UserError(_('You are not allowed to approve credit.'))

        if not is_admin:
            if not self.credit_approval_note or not self.credit_approval_note.strip():
                raise UserError(_('Credit Approval Note wajib diisi sebelum melakukan approval.'))

        self.write({
            'credit_state': 'approved',
            'credit_approved_by': user.id,
            'credit_approved_date': fields.Datetime.now(),
        })
        return True

    def action_credit_reject(self):
        self.ensure_one()

        if not self.env.user.has_group('custom_credit.group_credit_approver'):
            raise UserError(_('You are not allowed to reject credit.'))
        self.write({
            'credit_state': 'rejected',
        })
        return True