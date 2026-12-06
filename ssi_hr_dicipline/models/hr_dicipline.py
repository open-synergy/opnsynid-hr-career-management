# Copyright 2022 OpenSynergy Indonesia
# Copyright 2022 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models

from odoo.addons.ssi_decorator import ssi_decorator


class HrDicipline(models.Model):
    """Disciplinary action recorded against an employee.

    A transactional document with confirm, multiple approval, done and
    cancel states. It stores the discipline type, the reasons and the
    period the disciplinary action applies to.
    """

    _name = "hr.dicipline"
    _inherit = [
        "mixin.transaction_confirm",
        "mixin.transaction_done",
        "mixin.transaction_cancel",
        "mixin.employee_document",
        "mixin.date_duration",
    ]
    _description = "Employee Dicipline"

    # Multiple Approval Attribute
    _approval_from_state = "draft"
    _approval_to_state = "done"
    _approval_state = "confirm"
    _after_approved_method = "action_done"

    # Attributes related to add element on view automatically
    _automatically_insert_view_element = True
    _automatically_insert_done_button = False
    _automatically_insert_done_policy_fields = False

    # Attributes related to add element on form view automatically
    _automatically_insert_multiple_approval_page = True
    _statusbar_visible_label = "draft,confirm,done"
    _policy_field_order = [
        "confirm_ok",
        "approve_ok",
        "reject_ok",
        "restart_approval_ok",
        "cancel_ok",
        "restart_ok",
        "manual_number_ok",
    ]
    _header_button_order = [
        "action_confirm",
        "action_approve_approval",
        "action_reject_approval",
        "%(ssi_transaction_cancel_mixin.base_select_cancel_reason_action)d",
        "action_restart",
    ]

    # Attributes related to add element on search view automatically
    _state_filter_order = [
        "dom_draft",
        "dom_confirm",
        "dom_reject",
        "dom_done",
        "dom_cancel",
    ]

    # Mixin duration attribute
    _date_start_readonly = True
    _date_end_readonly = True
    _date_start_states_list = ["draft"]
    _date_start_states_readonly = ["draft"]
    _date_end_states_list = ["draft"]
    _date_end_states_readonly = ["draft"]

    # Sequence attribute
    _create_sequence_state = "done"

    type_id = fields.Many2one(
        string="Type",
        comodel_name="hr.dicipline_type",
        required=True,
        copy=False,
        readonly=True,
        states={"draft": [("readonly", False)]},
    )
    date = fields.Date(
        string="Date Dicipline",
        required=True,
        copy=False,
        readonly=True,
        states={"draft": [("readonly", False)]},
    )
    sanction_type_id = fields.Many2one(
        string="Sanction Type",
        comodel_name="hr.dicipline_sanction_type",
        compute="_compute_sanction_type_id",
        compute_sudo=True,
        store=True,
        readonly=False,
        copy=False,
        states={
            "confirm": [("readonly", True)],
            "done": [("readonly", True)],
            "cancel": [("readonly", True)],
            "reject": [("readonly", True)],
        },
        help="Sanction given by this dicipline. Proposed from the default "
        "sanction type of the dicipline type and can be changed while "
        "the document is a draft.",
    )
    sanction_ids = fields.One2many(
        string="Sanctions",
        comodel_name="hr.employee_sanction",
        inverse_name="dicipline_id",
        readonly=True,
        help="Employee sanctions created from this dicipline.",
    )
    reason_ids = fields.Many2many(
        string="Reason",
        comodel_name="hr.dicipline_reason",
        relation="rel_hr_dicipline_2_reason",
        column1="dicipline_id",
        column2="reason_id",
        required=True,
        copy=False,
        readonly=True,
        states={"draft": [("readonly", False)]},
    )
    state = fields.Selection(
        string="State",
        selection=[
            ("draft", "Draft"),
            ("confirm", "Waiting for Approval"),
            ("done", "Done"),
            ("cancel", "Cancelled"),
            ("reject", "Rejected"),
        ],
        default="draft",
        copy=False,
    )

    @api.depends("type_id")
    def _compute_sanction_type_id(self):
        """Propose the default sanction type of the dicipline type.

        Only ``type_id`` triggers the compute, so changing the master
        data never reaches a document that is already final.
        """
        for record in self:
            result = False
            if record.type_id.default_sanction_type_id:
                result = record.type_id.default_sanction_type_id
            record.sanction_type_id = result

    @ssi_decorator.insert_on_form_view()
    def _insert_form_element(self, view_arch):
        if self._automatically_insert_view_element:
            view_arch = self._reconfigure_statusbar_visible(view_arch)
        return view_arch

    @api.model
    def _get_policy_field(self):
        res = super()._get_policy_field()
        policy_field = [
            "confirm_ok",
            "approve_ok",
            "done_ok",
            "cancel_ok",
            "reject_ok",
            "restart_ok",
            "restart_approval_ok",
            "manual_number_ok",
        ]
        res += policy_field
        return res

    @ssi_decorator.post_done_action()
    def _10_create_employee_sanction(self):
        """Create the employee sanction when the document is done.

        Nothing is created without a sanction type or when an open
        sanction of this document already exists.
        """
        self.ensure_one()
        if not self.sanction_type_id:
            return True
        if self.sanction_ids.filtered(lambda r: r.state == "open"):
            return True
        self.env["hr.employee_sanction"].create(self._prepare_employee_sanction_data())

    def _prepare_employee_sanction_data(self):
        """Prepare the values of the employee sanction.

        The end date is computed once from the duration of the sanction
        type, so later changes of the master data do not alter it.

        :return: values for ``hr.employee_sanction.create``
        :rtype: dict
        """
        self.ensure_one()
        date_end = False
        duration = self.sanction_type_id.duration_id
        if duration:
            date_end = duration.get_duration(self.date_start)
        return {
            "employee_id": self.employee_id.id,
            "sanction_type_id": self.sanction_type_id.id,
            "dicipline_id": self.id,
            "date_start": self.date_start,
            "date_end": date_end,
            "state": "open",
        }

    @ssi_decorator.post_cancel_action()
    def _10_cancel_employee_sanction(self):
        """Mark the open sanctions of this document as cancelled."""
        self.ensure_one()
        self.sanction_ids.filtered(lambda r: r.state == "open").write(
            {"state": "cancel"}
        )
