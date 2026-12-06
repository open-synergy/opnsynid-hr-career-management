# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class HrDiciplineSanctionType(models.Model):
    """Master data of the sanction types given by a disciplinary action.

    A sanction type optionally carries a duration; without one the
    sanction has no end date.
    """

    _name = "hr.dicipline_sanction_type"
    _inherit = ["mixin.master_data"]
    _description = "Employee Dicipline Sanction Type"

    name = fields.Char(
        string="Employee Dicipline Sanction Type",
    )
    duration_id = fields.Many2one(
        string="Duration",
        comodel_name="base.duration",
        help="Duration of a sanction of this type, counted from the start "
        "date of the dicipline document. Leave empty for a sanction "
        "without an end date.",
    )
