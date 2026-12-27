"""Run one keyboard and profile suite on the nested compositor at an exact window scale."""
import os
from pathlib import Path
import sys
import unittest

if __name__ == "__main__":
    if (not __debug__ or os.getuid() != 1001 or Path.home() != Path("/home/test")
            or Path.cwd() != Path("/src") or not Path("/run/orla/fixture").is_file()
            or os.environ.get("WAYLAND_DISPLAY") != "wayland-test"):
        raise SystemExit("Use bash tests/native/run_layout_cycle.sh --appearance")
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from PySide6.QtTest import QTest
    from test_appearance_preset import AppearancePresetTests

    class WaylandAppearanceTests(AppearancePresetTests):
        def setUp(self):
            super().setUp()
            self.assertEqual(self.app.platformName(), "wayland")
            self.assertTrue(QTest.qWaitForWindowExposed(self.window, 3000))
            # The screen can advertise an integer scale before the compositor
            # negotiates fractional scaling for the actual window.
            scale = float(sys.argv[1])
            for _ in range(50):
                if self.window.devicePixelRatio() == scale:
                    break
                QTest.qWait(20)
            self.assertAlmostEqual(self.window.devicePixelRatio(), scale)

    cases = (
        "test_collapsed_catalog_skips_choices_and_space_enters_first_choice",
        "test_keyboard_import_apply_and_escape_cancel_fit_420_pixels",
        "test_catalog_keyboard_choice_previews_then_apply_and_undo_preserve_private_data",
        "test_applied_catalog_preset_can_be_undone_after_popup_reopens",
        "test_catalog_tab_backtab_return_and_escape_keep_focus_visible_without_writes",
        "test_beta_import_keeps_saved_profiles_compatible_with_rollback",
    )
    result = unittest.TextTestRunner().run(unittest.TestSuite(WaylandAppearanceTests(name) for name in cases))
    if not result.wasSuccessful() or result.skipped:
        raise SystemExit(1)
