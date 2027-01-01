# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression


class HrEmployeeSanction(models.Model):
    """Sanction currently or formerly applied to an employee.

    Created automatically when a dicipline document is done and set to
    cancelled when that document is cancelled. It is never deleted, so
    the sanction history of an employee stays complete.
    """

    _name = "hr.employee_sanction"
    _inherit = ["mail.thread"]
    _description = "Employee Sanction"
    _order = "date_start desc, id desc"

    employee_id = fields.Many2one(
        string="Employee",
        comodel_name="hr.employee",
        required=True,
        readonly=True,
        ondelete="restrict",
        index=True,
        help="Employee who receives the sanction.",
    )
    company_id = fields.Many2one(
        string="Company",
        comodel_name="res.company",
        related="dicipline_id.company_id",
        store=True,
        compute_sudo=True,
        readonly=True,
        help="Company of the dicipline document that created the sanction.",
    )
    sanction_type_id = fields.Many2one(
        string="Sanction Type",
        comodel_name="hr.dicipline_sanction_type",
        required=True,
        readonly=True,
        ondelete="restrict",
        help="Type of the sanction.",
    )
    dicipline_id = fields.Many2one(
        string="Dicipline",
        comodel_name="hr.dicipline",
        required=True,
        readonly=True,
        ondelete="restrict",
        index=True,
        help="Dicipline document that created the sanction.",
    )
    date_start = fields.Date(
        string="Date Start",
        required=True,
        readonly=True,
        help="Date the sanction starts.",
    )
    date_end = fields.Date(
        string="Date End",
        tracking=True,
        states={"cancel": [("readonly", True)]},
        help="Date the sanction ends. Empty means no end date.",
    )
    state = fields.Selection(
        string="State",
        selection=[
            ("open", "Open"),
            ("cancel", "Cancelled"),
        ],
        default="open",
        required=True,
        readonly=True,
        tracking=True,
        help="Open: the sanction is recorded. Cancelled: the dicipline "
        "document that created it was cancelled.",
    )
    is_active = fields.Boolean(
        string="Active Today",
        compute="_compute_is_active",
        compute_sudo=True,
        search="_search_is_active",
        help="Checked when the sanction is open, has started and has not "
        "ended as of today.",
    )

    def name_get(self):
        """Build the display name of each sanction.

        :return: Pairs of record id and ``<employee> - <type> (<start>)``.
        :rtype: list
        """
        result = []
        for record in self:
            name = "%s - %s (%s)" % (
                record.employee_id.name,
                record.sanction_type_id.name,
                fields.Date.to_string(record.date_start),
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search sanctions by employee, sanction type or dicipline number.

        An empty name or a negative operator falls back to the standard
        search.

        :param str name: Text typed by the user.
        :param list args: Extra search domain.
        :param str operator: Comparison operator applied to ``name``.
        :param int limit: Maximum number of records returned.
        :param int name_get_uid: User used to check access rights.
        :return: Ids of the matching sanctions.
        """
        if not name or operator in expression.NEGATIVE_TERM_OPERATORS:
            return super()._name_search(
                name,
                args=args,
                operator=operator,
                limit=limit,
                name_get_uid=name_get_uid,
            )
        domain = [
            "|",
            "|",
            ("employee_id.name", operator, name),
            ("sanction_type_id.name", operator, name),
            ("dicipline_id.name", operator, name),
        ]
        return self._search(
            expression.AND([domain, args or []]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )

    @api.depends("state", "date_start", "date_end")
    def _compute_is_active(self):
        """Compute whether each sanction applies today.

        A sanction applies when it is open, its start date is not later
        than today and its end date is empty or not earlier than today.
        """
        today = fields.Date.context_today(self)
        for record in self:
            result = False
            if (
                record.state == "open"
                and record.date_start
                and record.date_start <= today
                and (not record.date_end or record.date_end >= today)
            ):
                result = True
            record.is_active = result

    @api.model
    def _search_is_active(self, operator, value):
        """Translate a search on ``is_active`` into a domain.

        :param str operator: ``=`` or ``!=``.
        :param bool value: Boolean the field is compared with.
        :return: Domain equivalent to the compute method.
        :rtype: list
        :raises ValueError: When the operator is not supported.
        """
        if operator not in ("=", "!="):
            raise ValueError("Unsupported operator %s" % operator)
        today = fields.Date.context_today(self)
        active_domain = [
            ("state", "=", "open"),
            ("date_start", "<=", today),
            "|",
            ("date_end", "=", False),
            ("date_end", ">=", today),
        ]
        want_active = bool(value) == (operator == "=")
        if want_active:
            return active_domain
        return [
            "|",
            "|",
            ("state", "!=", "open"),
            ("date_start", ">", today),
            "&",
            ("date_end", "!=", False),
            ("date_end", "<", today),
        ]
