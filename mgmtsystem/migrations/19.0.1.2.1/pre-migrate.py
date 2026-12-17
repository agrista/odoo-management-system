# Copyright 2026 Agrista
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
import logging

_logger = logging.getLogger(__name__)

OLD = "view_mgmtsystem_configuration"
NEW = "res_config_settings_view_form"


def migrate(cr, version):
    """Reuse the 17.0 settings view under its 19.0 XML id.

    In 17.0 the settings view was ``mgmtsystem.view_mgmtsystem_configuration``;
    in 19.0 it is ``mgmtsystem.res_config_settings_view_form``. Without this,
    the old view (which still references removed fields such as
    ``module_mgmtsystem_health_safety_manual``) stays in the database while
    the new view is created, and validating the combined settings form fails.
    """
    cr.execute(
        "SELECT 1 FROM ir_model_data WHERE module = 'mgmtsystem' AND name = %s",
        (NEW,),
    )
    if not cr.fetchone():
        cr.execute(
            """UPDATE ir_model_data SET name = %s
               WHERE module = 'mgmtsystem' AND name = %s AND model = 'ir.ui.view'""",
            (NEW, OLD),
        )
        _logger.info("Renamed mgmtsystem.%s to %s (%s rows)", OLD, NEW, cr.rowcount)
        return
    # The new id already exists: drop the stale 17.0 view instead.
    cr.execute(
        """SELECT res_id FROM ir_model_data
           WHERE module = 'mgmtsystem' AND name = %s AND model = 'ir.ui.view'""",
        (OLD,),
    )
    row = cr.fetchone()
    if row:
        cr.execute("DELETE FROM ir_ui_view WHERE id = %s", row)
        cr.execute(
            "DELETE FROM ir_model_data WHERE module = 'mgmtsystem' AND name = %s",
            (OLD,),
        )
        _logger.info("Deleted stale view mgmtsystem.%s", OLD)
