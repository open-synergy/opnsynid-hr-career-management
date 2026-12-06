# Copyright 2022 OpenSynergy Indonesia
# Copyright 2022 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class HrDiciplineType(models.Model):
    """Master data of the types of an employee disciplinary action."""

    _name = "hr.dicipline_type"
    _inherit = ["mixin.master_data"]
    _description = "Employee Dicipline Reason"

    name = fields.Char(
        string="Employee Dicipline Reason",
    )
    default_sanction_type_id = fields.Many2one(
        string="Default Sanction Type",
        comodel_name="hr.dicipline_sanction_type",
        help="Sanction type proposed on a dicipline document of this type.",
    )
