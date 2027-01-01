# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase
from psycopg2 import IntegrityError

from odoo.tests import tagged
from odoo.tools import mute_logger


@tagged("post_install", "-at_install")
class TestHrDicipline(YamlTransactionCase):
    """Scenario tests for ``hr.dicipline`` and its master data."""

    def test_master_data(self):
        """Run the type and reason create, edit and unlink scenarios."""
        self.run_yaml_scenario("test_data_hr_dicipline_master.yaml")

    def test_workflow(self):
        """Run the dicipline workflow and negative path scenarios."""
        self.run_yaml_scenario("test_data_hr_dicipline_workflow.yaml")

    def test_sanction(self):
        """Run the sanction master, inheritance, automation and access."""
        self.run_yaml_scenario("test_data_hr_dicipline_sanction.yaml")

    def test_data_ownership(self):
        """Run the company, child companies and all visibility scenario."""
        self.run_yaml_scenario("test_data_hr_dicipline_ownership.yaml")

    def test_sanction_display_name(self):
        """Check the display name and the m2o search of a sanction.

        Pure Python -- trigger P1 (L-01: ``action: call`` discards the
        return value of ``name_get`` and ``name_search``).
        """
        reason = self.env["hr.dicipline_reason"].create(
            {"name": "Test Name Reason", "code": "/"}
        )
        dicipline_type = self.env["hr.dicipline_type"].create(
            {"name": "Test Name Type", "code": "/"}
        )
        employee = self.env["hr.employee"].create({"name": "Test Name Employee"})
        dicipline = self.env["hr.dicipline"].create(
            {
                "employee_id": employee.id,
                "type_id": dicipline_type.id,
                "reason_ids": [(6, 0, reason.ids)],
                "date": "2026-01-10",
                "date_start": "2026-01-10",
                "date_end": "2026-02-10",
            }
        )
        sanctions = self.env["hr.employee_sanction"]
        for type_name in ("Test Warning Alpha", "Test Warning Beta"):
            sanction_type = self.env["hr.dicipline_sanction_type"].create(
                {"name": type_name, "code": "/"}
            )
            sanctions += self.env["hr.employee_sanction"].create(
                {
                    "employee_id": employee.id,
                    "sanction_type_id": sanction_type.id,
                    "dicipline_id": dicipline.id,
                    "date_start": "2026-01-10",
                }
            )
        alpha, beta = sanctions

        expected = "Test Name Employee - Test Warning Alpha (2026-01-10)"
        self.assertEqual(alpha.name_get(), [(alpha.id, expected)])

        found = self.env["hr.employee_sanction"].name_search("Alpha")
        found_ids = [record_id for record_id, _name in found]
        self.assertIn(alpha.id, found_ids)
        self.assertNotIn(beta.id, found_ids)

    @mute_logger("odoo.sql_db")
    def test_type_required(self):
        """Reject creating a dicipline without a type.

        Pure Python -- trigger P5 (L-22: ``psycopg2.IntegrityError`` is
        outside the 12 error types ``expect_error`` understands).
        ``mute_logger("odoo.sql_db")`` silences the PostgreSQL ERROR line,
        otherwise ``oca_checklog_odoo`` fails the CI.
        """
        reason = self.env["hr.dicipline_reason"].create(
            {"name": "Test Required Reason", "code": "/"}
        )
        employee = self.env["hr.employee"].create({"name": "Test Required Employee"})
        with self.assertRaises(IntegrityError), self.env.cr.savepoint():
            self.env["hr.dicipline"].create(
                {
                    "employee_id": employee.id,
                    "reason_ids": [(6, 0, reason.ids)],
                    "date": "2026-02-01",
                    "date_start": "2026-02-01",
                    "date_end": "2026-03-01",
                }
            )
