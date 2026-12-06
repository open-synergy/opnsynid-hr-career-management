# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    employee_sanction_ids = fields.One2many(
        string="Sanctions",
        comodel_name="hr.employee_sanction",
        inverse_name="employee_id",
        readonly=True,
        help="Sanctions recorded for this employee.",
    )
