"""Portable appearance uses the real profile writer and dock presentation."""
import json
import unittest
from pathlib import Path

import test_profiles_dock as fixtures
from PySide6.QtCore import Qt, QObject, QUrl
from PySide6.QtGui import QAccessible, QAccessibleActionInterface, QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickItem
from PySide6.QtTest import QSignalSpy, QTest


class AppearancePresetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QGuiApplication.instance() or QGuiApplication([])

    def setUp(self):
        self.engine = QQmlApplicationEngine()
        self.warnings = []
        self.engine.warnings.connect(lambda values: self.warnings.extend(value.toString() for value in values))
        self.engine.load(QUrl.fromLocalFile(str(Path(__file__).with_name("AppearancePresetHarness.qml").resolve())))
        self.assertTrue(self.engine.rootObjects(), self.warnings)
        self.window = self.engine.rootObjects()[0]
        self.config = self.window.findChild(QObject, "configuration")
        self.dock = self.window.findChild(QQuickItem, "dock")
        self.popup = self.window.findChild(QObject, "settingsPopup")
        QTest.qWait(20)
    tearDown = fixtures.ProfilesDockTests.tearDown
    dispose = fixtures.ProfilesDockTests.dispose
    evaluate = fixtures.ProfilesDockTests.evaluate
    command = fixtures.ProfilesDockTests.command
    initialize = fixtures.ProfilesDockTests.initialize
    owned_item = fixtures.ProfilesDockTests.owned_item
    focus = fixtures.ProfilesDockTests.focus
    settle = fixtures.ProfilesDockTests.settle
    flat = fixtures.ProfilesDockTests.flat

    widget_drag_points = fixtures.ProfilesDockTests.widget_drag_points
    accessible_named = fixtures.ProfilesDockTests.accessible_named
    accessible_press_combo_option = fixtures.ProfilesDockTests.accessible_press_combo_option
    test_profile_selector_accessible_press_defers_selection_until_use = fixtures.ProfilesDockTests.test_profile_selector_accessible_press_defers_selection_until_use
    test_default_selector_accessible_press_changes_only_default_without_opt_in = fixtures.ProfilesDockTests.test_default_selector_accessible_press_changes_only_default_without_opt_in
    test_settings_tabs_expose_press_and_select_once_through_accessibility = fixtures.ProfilesDockTests.test_settings_tabs_expose_press_and_select_once_through_accessibility
    test_widget_regions_and_rows_are_named_in_the_accessible_tree = fixtures.ProfilesDockTests.test_widget_regions_and_rows_are_named_in_the_accessible_tree
    test_focused_widget_controls_reveal_the_whole_row_in_a_short_viewport = fixtures.ProfilesDockTests.test_focused_widget_controls_reveal_the_whole_row_in_a_short_viewport
    test_widget_drag_restores_grip_focus_after_delegate_rebuild = fixtures.ProfilesDockTests.test_widget_drag_restores_grip_focus_after_delegate_rebuild
    test_widget_drag_cannot_initialize_legacy_or_write_a_readonly_profile = fixtures.ProfilesDockTests.test_widget_drag_cannot_initialize_legacy_or_write_a_readonly_profile
    test_widget_drag_commit_preserves_newer_unrelated_focus = fixtures.ProfilesDockTests.test_widget_drag_commit_preserves_newer_unrelated_focus
    test_widget_drag_click_self_outside_and_escape_leave_saved_order_unchanged = fixtures.ProfilesDockTests.test_widget_drag_click_self_outside_and_escape_leave_saved_order_unchanged
    test_widget_drag_invalidated_while_held_never_writes_a_stale_order = fixtures.ProfilesDockTests.test_widget_drag_invalidated_while_held_never_writes_a_stale_order

    def open_catalog(self):
        disclosure = self.owned_item('appearancePresetCatalogDisclosure')
        self.assertIsNotNone(disclosure)
        if not disclosure.property('checked'):
            self.focus(disclosure)
            QTest.keyClick(self.window, Qt.Key_Space)
            self.settle(lambda: disclosure.property('checked'))
        self.assertTrue(self.owned_item('appearancePresetCatalog-essencial').isVisible())
        return disclosure

    def appearance_context_snapshot(self, desktop):
        snapshot = {
            'outputName': 'Synthetic-output',
            'activity': {'status': 'ready', 'currentId': 'activity',
                         'ids': ['activity'], 'names': ['Synthetic activity']},
            'desktop': {'status': 'ready', 'currentId': desktop,
                        'ids': ['d0', 'd1'], 'names': ['Synthetic zero', 'Synthetic one']},
        }
        self.assertNotEqual(self.dock.metaObject().indexOfProperty('sourceContextSnapshot'), -1)
        # ContextState accepts plain data properties, matching its QML source adapter.
        self.evaluate('sourceContextSnapshot = ' + json.dumps(snapshot))

    def prepare_automatic_appearance(self, desktop):
        previous = QAccessible.isActive()
        QAccessible.setActive(True)
        self.addCleanup(QAccessible.setActive, previous)
        self.initialize()
        self.config.setProperty('contextsJSON', json.dumps({
            'formatVersion': '0.1-experimental', 'activityBindings': [],
            'desktopBindings': [{'contextId': 'd1', 'lastKnownName': 'Synthetic one', 'profileId': 'personal'}],
        }))
        self.appearance_context_snapshot(desktop)
        self.config.setProperty('autoContextDefaultProfile', 'work')
        self.config.setProperty('autoContextEnabled', True)
        self.settle(lambda: self.evaluate('profiles.activeProfileId') == ('work' if desktop == 'd0' else 'personal'))
        self.popup.setProperty('heightBudget', 420)
        self.evaluate('open()', self.popup)
        self.settle(lambda: self.popup.property('visible'))

    def press_appearance_control(self, object_name, checked=None):
        control = self.owned_item(object_name)
        self.assertIsNotNone(control)
        self.focus(control)  # Public focus also reveals a footer below the viewport.
        interface = QAccessible.queryAccessibleInterface(control)
        self.assertIsNotNone(interface)
        self.assertFalse(interface.state().disabled)
        self.assertFalse(interface.state().invisible)
        self.assertFalse(interface.state().offscreen)
        if checked is not None:
            self.assertEqual(interface.role(), QAccessible.Role.CheckBox)
            self.assertEqual(interface.state().checked, checked)
        actions = interface.actionInterface()
        self.assertIsNotNone(actions)
        press = QAccessibleActionInterface.pressAction()
        self.assertIn(press, actions.actionNames())
        actions.doAction(press)

    def test_automatic_context_waits_for_public_theme_preview_then_cancel(self):
        self.prepare_automatic_appearance('d0')
        before = self.config.property('profilesJSON')
        flat = self.flat()
        timer = {key: self.config.property(key) for key in
                 ('timerDeadline', 'timerRemaining', 'timerBreak', 'completedFocus')}
        self.press_appearance_control('appearanceThemepaper', checked=False)
        self.assertTrue(QAccessible.queryAccessibleInterface(self.owned_item('appearanceThemepaper')).state().checked)
        self.appearance_context_snapshot('d1')
        QTest.qWait(40)
        self.assertEqual(self.evaluate('profiles.activeProfileId'), 'work')
        self.assertEqual(self.config.property('profilesJSON'), before)
        self.assertTrue(QAccessible.queryAccessibleInterface(self.owned_item('appearanceThemepaper')).state().checked)
        self.assertTrue(self.owned_item('appearanceApply').isEnabled())
        self.press_appearance_control('appearanceCancel')
        self.settle(lambda: not self.popup.property('visible') and self.evaluate('profiles.activeProfileId') == 'personal')
        expected = json.loads(before)
        expected['activeProfileId'] = 'personal'
        self.assertEqual(json.loads(self.config.property('profilesJSON')), expected)
        self.evaluate('open()', self.popup)
        self.settle(lambda: self.popup.property('visible'))
        self.assertTrue(QAccessible.queryAccessibleInterface(self.owned_item('appearanceThemeglass')).state().checked)
        self.assertFalse(QAccessible.queryAccessibleInterface(self.owned_item('appearanceThemepaper')).state().checked)
        self.press_appearance_control('appearanceCancel')
        self.settle(lambda: not self.popup.property('visible'))
        self.assertEqual(self.flat(), flat)
        self.assertEqual({key: self.config.property(key) for key in timer}, timer)
        self.assertEqual(self.warnings, [])

    def test_public_theme_apply_undo_stays_scoped_until_automatic_context_close(self):
        self.prepare_automatic_appearance('d1')
        before_raw = self.config.property('profilesJSON')
        before = json.loads(before_raw)
        flat = self.flat()
        timer = {key: self.config.property(key) for key in
                 ('timerDeadline', 'timerRemaining', 'timerBreak', 'completedFocus')}
        self.press_appearance_control('appearanceThemepaper', checked=False)
        self.appearance_context_snapshot('d0')
        QTest.qWait(40)
        self.assertEqual(self.config.property('profilesJSON'), before_raw)
        self.assertEqual(self.evaluate('profiles.activeProfileId'), 'personal')
        self.assertTrue(QAccessible.queryAccessibleInterface(self.owned_item('appearanceThemepaper')).state().checked)
        self.press_appearance_control('appearanceApply')
        self.assertTrue(self.popup.property('visible'))
        self.assertEqual(self.evaluate('profiles.activeProfileId'), 'personal')
        applied = json.loads(self.config.property('profilesJSON'))
        personal = next(profile for profile in applied['profiles'] if profile['id'] == 'personal')
        appearance = json.loads(personal['appearance']['appearanceJSON'])
        original_appearance = next(profile for profile in before['profiles'] if profile['id'] == 'personal')['appearance']
        self.assertEqual(appearance, {
            'formatVersion': '0.1-experimental', 'baseTheme': 'paper',
            'tokens': {'foreground': '#252b35', 'muted': '#606c79', 'accent': '#167361',
                       'surface': '#f4f0e8', 'border': '#cec9bf', 'radius': 21, 'spacing': 5,
                       'opacity': 1, 'iconSize': original_appearance['iconSize'],
                       'reducedMotion': not original_appearance['animations']},
        })
        expected = json.loads(before_raw)
        next(profile for profile in expected['profiles'] if profile['id'] == 'personal')['appearance']['appearanceJSON'] = personal['appearance']['appearanceJSON']
        self.assertEqual(applied, expected, 'Apply changes only the selected profile appearance JSON')
        self.press_appearance_control('appearanceUndo')
        self.assertEqual(json.loads(self.config.property('profilesJSON')), before)
        self.assertEqual(self.evaluate('profiles.activeProfileId'), 'personal')
        self.assertFalse(QAccessible.queryAccessibleInterface(self.owned_item('appearanceThemepaper')).state().checked)
        self.press_appearance_control('appearanceThemepaper', checked=False)
        self.press_appearance_control('appearanceApply')
        self.assertEqual(json.loads(self.config.property('profilesJSON')), applied)
        self.press_appearance_control('appearanceCancel')
        self.settle(lambda: not self.popup.property('visible') and self.evaluate('profiles.activeProfileId') == 'work')
        expected['activeProfileId'] = 'work'
        self.assertEqual(json.loads(self.config.property('profilesJSON')), expected)
        self.evaluate('open()', self.popup)
        self.settle(lambda: self.popup.property('visible'))
        self.assertTrue(QAccessible.queryAccessibleInterface(self.owned_item('appearanceThemeglass')).state().checked)
        self.assertFalse(QAccessible.queryAccessibleInterface(self.owned_item('appearanceThemepaper')).state().checked)
        self.press_appearance_control('appearanceCancel')
        self.settle(lambda: not self.popup.property('visible'))
        self.assertEqual(self.flat(), flat)
        self.assertEqual({key: self.config.property(key) for key in timer}, timer)
        self.assertEqual(self.warnings, [])

    def test_desktop_lifecycle_preserves_manual_choice_and_binding_identity(self):
        self.context_lifecycle('desktop')

    def test_activity_lifecycle_preserves_manual_choice_and_binding_identity(self):
        self.context_lifecycle('activity')

    def context_lifecycle(self, domain):
        previous = QAccessible.isActive()
        QAccessible.setActive(True)
        self.addCleanup(QAccessible.setActive, previous)
        self.initialize()
        anchor, subject, replacement = ('r', 'a', 'c') if domain == 'activity' else ('d0', 'd1', 'd2')
        anchor_profile = 'games' if domain == 'activity' else 'work'
        associations = [{'contextId': subject, 'lastKnownName': 'Synthetic one', 'profileId': 'personal'}]
        if domain == 'desktop':
            associations.insert(0, {'contextId': anchor, 'lastKnownName': 'Synthetic zero', 'profileId': 'work'})
        bindings = json.dumps({
            'formatVersion': '0.1-experimental',
            'activityBindings': associations if domain == 'activity' else [],
            'desktopBindings': associations if domain == 'desktop' else [],
        }, indent=2)
        self.config.setProperty('contextsJSON', bindings)

        def snapshot(current, ids, names, status='ready'):
            selected = {'status': status, 'currentId': current, 'ids': ids, 'names': names}
            self.evaluate('sourceContextSnapshot = ' + json.dumps({
                'outputName': 'Synthetic-output',
                'activity': selected if domain == 'activity' else {'status': 'ready', 'currentId': 'activity-a',
                             'ids': ['activity-a'], 'names': ['Synthetic activity']},
                'desktop': selected if domain == 'desktop' else {'status': 'ready', 'currentId': 'desktop-zero',
                            'ids': ['desktop-zero'], 'names': ['Synthetic desktop']},
            }))

        snapshot(subject, [anchor, subject], ['Synthetic zero', 'Synthetic one'])
        self.config.setProperty('autoContextDefaultProfile', 'games')
        self.config.setProperty('autoContextEnabled', True)
        self.settle(lambda: self.evaluate('profiles.activeProfileId') == 'personal')
        original = json.loads(self.config.property('profilesJSON'))
        flat = self.flat()
        timer = {key: self.config.property(key) for key in
                 ('timerDeadline', 'timerRemaining', 'timerBreak', 'completedFocus', 'focusMinutes', 'breakMinutes')}

        def preserved(profile):
            expected = json.loads(json.dumps(original))
            expected['activeProfileId'] = profile
            self.assertEqual(json.loads(self.config.property('profilesJSON')), expected)
            self.assertEqual(self.config.property('contextsJSON'), bindings)
            self.assertEqual(self.flat(), flat)
            self.assertEqual({key: self.config.property(key) for key in timer}, timer)
            self.assertTrue(self.config.property('autoContextEnabled'))
            self.assertEqual(self.config.property('autoContextDefaultProfile'), 'games')

        def tab(name):
            interface = self.accessible_named(name)
            self.assertEqual(interface.role(), QAccessible.Role.PageTab)
            self.assertFalse(interface.state().disabled)
            self.assertFalse(interface.state().invisible)
            self.assertFalse(interface.state().offscreen)
            actions = interface.actionInterface()
            self.assertIsNotNone(actions)
            press = QAccessibleActionInterface.pressAction()
            self.assertIn(press, actions.actionNames())
            actions.doAction(press)
            self.settle(lambda: self.accessible_named(name).state().checked)

        self.popup.setProperty('heightBudget', 420)
        self.evaluate('open()', self.popup)
        self.settle(lambda: self.popup.property('visible'))
        tab('Perfis')
        self.press_appearance_control('profileSelector')
        selector = self.owned_item('profileSelector')
        self.settle(lambda: self.evaluate('popup.visible', selector))
        self.accessible_press_combo_option(selector, 'Trabalho')
        preserved('personal')  # Navigation is pending until the actual Use action.
        self.press_appearance_control('profileUse')
        self.settle(lambda: self.evaluate('profiles.activeProfileId') == 'work')
        preserved('work')
        tab('Aparência')
        self.press_appearance_control('appearanceCancel')
        self.settle(lambda: not self.popup.property('visible'))
        QTest.qWait(40)
        preserved('work')
        manual_raw = self.config.property('profilesJSON')

        snapshot(subject, [anchor, subject], ['Synthetic zero', 'Synthetic renamed'])
        QTest.qWait(40)
        self.assertEqual(self.config.property('profilesJSON'), manual_raw)
        preserved('work')
        snapshot(subject, [anchor, subject], ['Synthetic zero', 'Synthetic one'])
        QTest.qWait(40)
        self.assertEqual(self.config.property('profilesJSON'), manual_raw)
        preserved('work')
        snapshot('', [], [], status='unavailable')  # Synthetic input, not a claimed native signal sequence.
        QTest.qWait(40)
        self.assertEqual(self.config.property('profilesJSON'), manual_raw)
        preserved('work')
        snapshot(anchor, [anchor], ['Synthetic zero'])
        QTest.qWait(40)
        preserved(anchor_profile)
        snapshot(anchor, [anchor, replacement], ['Synthetic zero', 'Synthetic one'])
        QTest.qWait(40)
        preserved(anchor_profile)
        snapshot(replacement, [anchor, replacement], ['Synthetic zero', 'Synthetic one'])
        self.settle(lambda: self.evaluate('profiles.activeProfileId') == 'games')
        preserved('games')  # Distinguishes both a leaked manual Work and name-bound Personal.

        self.evaluate('open()', self.popup)
        self.settle(lambda: self.popup.property('visible'))
        tab('Contextos')
        current = self.owned_item(domain + 'ContextName')
        stale = self.owned_item('stale' + domain.capitalize() + 'Bindings')
        self.assertIsNotNone(current)
        self.assertIsNotNone(stale)
        self.assertTrue(current.isVisible())
        self.assertEqual(current.property('text'), 'Synthetic one')
        self.assertTrue(stale.isVisible())
        self.assertEqual(stale.property('text'), '1 associação antiga preservada por ID')
        preserved('games')
        tab('Aparência')
        self.press_appearance_control('appearanceCancel')
        self.settle(lambda: not self.popup.property('visible'))
        preserved('games')
        self.assertEqual(self.warnings, [])

    def test_collapsed_catalog_skips_choices_and_space_enters_first_choice(self):
        self.initialize()
        self.popup.setProperty('heightBudget', 420)
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        before = self.config.property('profilesJSON')
        writes = QSignalSpy(self.config.profilesJSONChanged)
        disclosure = self.owned_item('appearancePresetCatalogDisclosure')
        self.assertIsNotNone(disclosure)
        interface = QAccessible.queryAccessibleInterface(disclosure)
        self.assertIsNotNone(interface)
        description = interface.text(QAccessible.Text.Description)
        for name in ("Essencial", "Maré", "Estúdio", "Jogo", "macOS"):
            self.assertIn(name, description)
        self.assertFalse(disclosure.property('checked'))
        for key in ('essencial', 'mare', 'estudio', 'jogo', 'macos'):
            self.assertFalse(self.owned_item('appearancePresetCatalog-' + key).isVisible())
        self.assertFalse(self.owned_item('appearancePresetJSON').isVisible())
        self.focus(disclosure)
        QTest.keyClick(self.window, Qt.Key_Tab)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearanceThemeglass')
        QTest.keyClick(self.window, Qt.Key_Backtab)
        self.assertEqual(self.window.activeFocusItem(), disclosure)
        QTest.keyClick(self.window, Qt.Key_Space)
        self.assertTrue(disclosure.property('checked'))
        QTest.keyClick(self.window, Qt.Key_Tab)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetCatalog-essencial')
        self.assertEqual(self.config.property('profilesJSON'), before)
        self.assertEqual(writes.count(), 0)
        self.assertEqual(self.warnings, [])

    def test_successful_preview_can_collapse_from_child_with_visible_status_and_focus(self):
        self.initialize()
        self.popup.setProperty('heightBudget', 420)
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        before = self.config.property('profilesJSON')
        writes = QSignalSpy(self.config.profilesJSONChanged)
        disclosure = self.open_catalog()
        choice = self.owned_item('appearancePresetCatalog-mare')
        self.focus(choice)
        QTest.keyClick(self.window, Qt.Key_Return)
        self.assertTrue(self.evaluate('appearancePreset.hasPreview'))
        self.assertTrue(disclosure.property('checked'), 'Choosing must keep the next preset reachable')
        self.assertEqual(self.window.activeFocusItem(), choice)
        disclosure.setProperty('checked', False)
        self.settle(lambda: not disclosure.property('checked'))
        self.assertEqual(self.window.activeFocusItem(), disclosure)
        self.assertFalse(choice.isVisible())
        status = self.owned_item('appearancePresetCatalogStatus')
        self.assertTrue(status.isVisible())
        self.assertIn('Em prévia: Maré', status.property('text'))
        self.assertTrue(self.evaluate('appearancePreset.hasPreview'))
        self.assertEqual(self.config.property('profilesJSON'), before)
        self.assertEqual(writes.count(), 0)
        self.assertEqual(self.warnings, [])

    def test_pending_invalid_portable_input_reveals_both_sections_and_cancel_resets(self):
        self.initialize()
        self.popup.setProperty('heightBudget', 420)
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        before = self.config.property('profilesJSON')
        writes = QSignalSpy(self.config.profilesJSONChanged)
        outer = self.owned_item('appearancePresetCatalogDisclosure')
        inner = self.owned_item('appearancePresetJSON')
        self.assertIsNotNone(outer)
        self.assertFalse(outer.property('checked'))
        raw = '{"synthetic":"incomplete portable appearance"}'
        self.evaluate('appearancePreset.setInputText(' + json.dumps(raw) + ')')
        self.settle(lambda: outer.property('checked') and inner.property('checked'))
        field = self.owned_item('appearancePresetInput')
        self.assertTrue(field.isVisible())
        self.assertEqual(field.property('text'), raw)
        self.assertTrue(self.evaluate('appearancePreset.pending'))
        for section in (inner, outer):
            section.setProperty('checked', False)
            self.assertTrue(section.property('checked'), 'Pending input must stay recoverable')
        self.assertFalse(self.evaluate('appearancePreset.previewImport()'))
        self.assertTrue(self.evaluate('appearancePreset.error.length > 0'))
        self.assertFalse(self.evaluate('appearancePreset.canApply'))
        for section in (inner, outer):
            section.setProperty('checked', False)
            self.assertTrue(section.property('checked'), 'Invalid input must stay recoverable')
        self.assertTrue(field.isVisible())
        self.assertEqual(field.property('text'), raw)
        self.assertTrue(self.owned_item('appearanceError').isVisible())
        self.focus(self.owned_item('appearanceCancel'))
        QTest.keyClick(self.window, Qt.Key_Space)
        self.settle(lambda: not self.popup.property('visible'))
        self.assertEqual(self.evaluate('appearancePreset.inputText'), '')
        self.assertEqual(self.evaluate('appearancePreset.error'), '')
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        self.assertFalse(outer.property('checked'))
        self.assertFalse(inner.property('checked'))
        self.assertFalse(field.isVisible())
        self.assertEqual(self.config.property('profilesJSON'), before)
        self.assertEqual(writes.count(), 0)
        self.assertEqual(self.warnings, [])

    def exported(self):
        self.assertTrue(self.evaluate("appearancePreset.exportSaved()"))
        payload = json.loads(self.evaluate("appearancePreset.exportText"))
        self.assertEqual(payload["formatVersion"], "1.0")
        self.assertEqual(payload["appearance"]["formatVersion"], "1.0")
        return payload

    def test_beta_import_keeps_saved_profiles_compatible_with_rollback(self):
        self.initialize()
        self.evaluate("appearance.begin()")
        before = self.config.property("profilesJSON")
        legacy = self.candidate()
        legacy["formatVersion"] = legacy["appearance"]["formatVersion"] = "0.1-experimental"
        self.preview(legacy)
        self.assertTrue(self.evaluate("appearancePreset.apply()"))
        saved = json.loads(self.config.property("profilesJSON"))
        active = next(p for p in saved["profiles"] if p["id"] == saved["activeProfileId"])
        self.assertEqual(json.loads(active["appearance"]["appearanceJSON"]), legacy["appearance"])
        self.assertTrue(self.evaluate("appearancePreset.undo()"))
        self.assertEqual(json.loads(self.config.property("profilesJSON")), json.loads(before))

    def candidate(self):
        data = self.exported()
        data['appearance']['baseTheme'] = 'paper'
        data['appearance']['tokens']['radius'] = 8
        data['appearance']['tokens']['reducedMotion'] = True
        data['widgets'].reverse()
        data['widgets'][0]['visible'] = True
        data['widgets'][-1]['visible'] = False
        return data

    def preview(self, data):
        self.evaluate("appearancePreset.setInputText(" + json.dumps(json.dumps(data)) + ")")
        self.assertTrue(self.evaluate("appearancePreset.previewImport()"))

    def test_theme_json_can_be_cleared_before_retrying_portable_preview(self):
        self.initialize()
        self.popup.setProperty('heightBudget', 420)
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        original = self.config.property('profilesJSON')
        theme = next((Path(__file__).resolve().parents[1] / 'themes/examples').glob('*.json')).read_text()
        self.evaluate('appearance.setThemeText(' + json.dumps(theme) + ')')
        self.assertTrue(self.evaluate('appearance.previewTheme()'))
        preview = self.evaluate('JSON.stringify(appearance.effective)')
        advanced = self.owned_item('appearanceAdvanced')
        advanced.setProperty('checked', False)
        self.assertFalse(self.owned_item('appearanceThemeInput').isVisible())
        data = self.candidate()
        self.evaluate('appearancePreset.setInputText(' + json.dumps(json.dumps(data)) + ')')
        self.assertFalse(self.evaluate('appearancePreset.previewImport()'))
        clear = self.owned_item('appearanceThemeClear')
        self.assertTrue(clear.isVisible())
        self.assertTrue(clear.isEnabled())
        self.assertFalse(self.owned_item('appearanceThemeInput').isEnabled())
        self.assertEqual(self.evaluate('JSON.stringify(appearance.effective)'), preview)
        self.focus(clear)
        QTest.keyClick(self.window, Qt.Key_Space)
        self.assertEqual(self.evaluate('appearance.themeText'), '')
        self.assertEqual(json.loads(self.evaluate('appearancePreset.inputText')), data)
        self.assertTrue(self.evaluate('appearancePreset.previewImport()'))
        self.assertEqual(self.config.property('profilesJSON'), original)
        self.assertTrue(self.evaluate('appearancePreset.canApply'))
        self.assertEqual(self.warnings, [])

    def test_combined_preview_apply_undo_preserves_other_data_and_writes_once(self):
        self.initialize()
        self.evaluate("appearance.begin()")
        before = self.config.property('profilesJSON')
        flat = self.flat()
        data = self.candidate()
        writes = QSignalSpy(self.config.profilesJSONChanged)
        self.preview(data)
        self.assertEqual(self.config.property('profilesJSON'), before)
        self.assertEqual(json.loads(self.evaluate('JSON.stringify(displayWidgets)')), data['widgets'])
        self.assertEqual(self.evaluate('appearance.effective.tokens.radius'), 8)
        self.assertFalse(self.command('select', 'personal'))
        self.assertTrue(self.evaluate('appearancePreset.apply()'))
        self.assertEqual(writes.count(), 1)
        saved = json.loads(self.config.property('profilesJSON'))
        original = json.loads(before)
        for profile in saved['profiles']:
            old = next(p for p in original['profiles'] if p['id'] == profile['id'])
            if profile['id'] != 'work':
                self.assertEqual(profile, old)
            else:
                self.assertEqual(profile['widgets'], data['widgets'])
                self.assertEqual(json.loads(profile['appearance']['appearanceJSON']),
                                 dict(data['appearance'], formatVersion='0.1-experimental'))
                for key in ('launchers', 'calendarEvents', 'currentDesktopOnly', 'showAudioHud'):
                    self.assertEqual(profile[key], old[key])
        self.assertEqual(self.flat(), flat)
        self.assertTrue(self.evaluate('appearancePreset.undo()'))
        self.assertEqual(writes.count(), 2)
        self.assertEqual(json.loads(self.config.property('profilesJSON')), original)
        self.assertEqual(self.flat(), flat)

    def test_automatic_preset_from_the_other_scheme_previews_and_applies(self):
        self.initialize()
        self.evaluate("appearance.begin()")
        # Exported in dark: the tokens carry Glass colors.
        data = self.candidate()
        data['appearance']['baseTheme'] = 'auto'
        self.evaluate("appearance.systemLight = true")
        self.preview(data)
        self.assertEqual(self.evaluate('appearance.effective.tokens.surface'), '#eef1f6')
        self.assertTrue(self.evaluate('appearancePreset.canApply'))
        self.assertTrue(self.evaluate('appearancePreset.apply()'))
        work = next(p for p in json.loads(self.config.property('profilesJSON'))['profiles'] if p['id'] == 'work')
        self.assertEqual(json.loads(work['appearance']['appearanceJSON'])['baseTheme'], 'auto')
        self.assertEqual(self.warnings, [])

    def test_keyboard_import_apply_and_escape_cancel_fit_420_pixels(self):
        self.initialize()
        self.popup.setProperty('heightBudget', 420)
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        before = self.config.property('profilesJSON')
        data = self.candidate()
        self.open_catalog()
        disclosure = self.owned_item('appearancePresetJSON')
        self.assertIsNotNone(disclosure)
        self.focus(disclosure)
        QTest.keyClick(self.window, Qt.Key_Space)
        field = self.owned_item('appearancePresetInput')
        field.setProperty('text', json.dumps(data))
        self.focus(field)
        QTest.keyClick(self.window, Qt.Key_Tab)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetPreview')
        QTest.keyClick(self.window, Qt.Key_Return)
        self.assertTrue(self.evaluate('appearancePreset.hasPreview'), self.evaluate('JSON.stringify({error:appearancePreset.error,text:appearancePreset.inputText,pending:appearancePreset.pending,editing:appearance.editing})'))
        self.assertEqual(self.config.property('profilesJSON'), before)
        self.assertEqual(json.loads(self.evaluate('JSON.stringify(displayWidgets)')), data['widgets'])
        self.focus(field)
        QTest.keyClick(self.window, Qt.Key_Escape)
        self.settle(lambda: not self.popup.property('visible'))
        self.assertEqual(self.config.property('profilesJSON'), before)
        self.assertEqual(self.evaluate('appearancePreset.inputText'), '')
        self.assertEqual(json.loads(self.evaluate('JSON.stringify(displayWidgets)')),
                         next(p for p in json.loads(before)['profiles'] if p['id'] == 'work')['widgets'])
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        self.preview(data)
        apply = self.owned_item('appearanceApply')
        self.focus(apply)
        QTest.keyClick(self.window, Qt.Key_Return)
        self.assertEqual(json.loads(self.evaluate('JSON.stringify(presentation.widgets)')), data['widgets'])
        self.focus(self.owned_item('appearanceUndo'))
        QTest.keyClick(self.window, Qt.Key_Return)
        self.assertEqual(json.loads(self.config.property('profilesJSON')), json.loads(before))

    def test_catalog_keyboard_choice_previews_then_apply_and_undo_preserve_private_data(self):
        self.initialize()
        self.popup.setProperty('heightBudget', 420)
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        before = self.config.property('profilesJSON')
        flat = self.flat()
        timers = {key: self.config.property(key) for key in ('timerDeadline', 'timerRemaining', 'timerBreak', 'completedFocus')}
        contexts = self.config.property('contextsJSON')
        writes = QSignalSpy(self.config.profilesJSONChanged)
        self.open_catalog()
        button = self.owned_item('appearancePresetCatalog-essencial')
        self.assertIsNotNone(button)
        self.assertFalse(self.owned_item('appearancePresetJSON').property('checked'))
        self.focus(button)
        height = button.height()
        QTest.keyClick(self.window, Qt.Key_Space)
        QTest.qWait(50)
        self.assertEqual(button.height(), height)
        label = self.owned_item('appearancePresetCatalogLabel-essencial')
        self.assertIn('Prévia', label.property('text'))
        self.assertLessEqual(label.property('implicitWidth'), label.width() + 1)
        from PySide6.QtCore import QRectF, QPointF
        caption = QRectF(label.mapToScene(QPointF()), label.size())
        parent = button.parentItem()
        while parent:
            if parent.property('clip') and parent.width() > 0 and parent.height() > 0:
                visible = QRectF(parent.mapToScene(QPointF()), parent.size())
                self.assertTrue(visible.adjusted(-1, -1, 1, 1).contains(caption))
            parent = parent.parentItem()
        self.assertTrue(self.evaluate('appearancePreset.hasPreview'))
        self.assertEqual(self.evaluate('appearance.effective.baseTheme'), 'paper')
        widgets = json.loads(self.evaluate('JSON.stringify(displayWidgets)'))
        self.assertEqual([w['id'] for w in widgets if w['visible']], ['clock', 'systemBattery'])
        self.assertEqual(self.config.property('profilesJSON'), before)
        self.assertEqual(writes.count(), 0)
        self.assertIn('Essencial', self.owned_item('appearancePresetCatalogStatus').property('text'))
        apply = self.owned_item('appearanceApply')
        QTest.mouseClick(self.window, Qt.LeftButton, Qt.NoModifier,
                         apply.mapToScene(apply.boundingRect().center()).toPoint())
        self.assertEqual(writes.count(), 1)
        saved, original = json.loads(self.config.property('profilesJSON')), json.loads(before)
        for profile in saved['profiles']:
            old = next(p for p in original['profiles'] if p['id'] == profile['id'])
            if profile['id'] != 'work':
                self.assertEqual(profile, old)
            else:
                for key in ('launchers', 'calendarEvents', 'currentDesktopOnly', 'showAudioHud'):
                    self.assertEqual(profile[key], old[key])
        undo = self.owned_item('appearanceUndo')
        QTest.mouseClick(self.window, Qt.LeftButton, Qt.NoModifier,
                         undo.mapToScene(undo.boundingRect().center()).toPoint())
        self.assertEqual(writes.count(), 2)
        self.assertEqual(json.loads(self.config.property('profilesJSON')), original)
        self.assertEqual(self.flat(), flat)
        self.assertEqual(self.config.property('contextsJSON'), contexts)
        for key, value in timers.items():
            self.assertEqual(self.config.property(key), value)

    def test_applied_catalog_preset_can_be_undone_after_popup_reopens(self):
        self.initialize()
        original = self.config.property('profilesJSON')
        writes = QSignalSpy(self.config.profilesJSONChanged)
        self.popup.setProperty('heightBudget', 420)
        shown = QSignalSpy(self.popup.aboutToShow)
        closed = QSignalSpy(self.popup.closed)
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        self.open_catalog()
        choice = self.owned_item('appearancePresetCatalog-estudio')
        selected = QSignalSpy(choice.clicked)
        self.focus(choice)
        QTest.keyClick(self.window, Qt.Key_Space)
        self.assertEqual(selected.count(), 1)
        self.assertTrue(self.evaluate('appearancePreset.hasPreview'))
        self.assertEqual(self.config.property('profilesJSON'), original)
        self.assertEqual(writes.count(), 0)
        apply = self.owned_item('appearanceApply')
        applied = QSignalSpy(apply.clicked)
        QTest.mouseClick(self.window, Qt.LeftButton, Qt.NoModifier,
                         apply.mapToScene(apply.boundingRect().center()).toPoint())
        self.assertEqual(applied.count(), 1)
        self.assertEqual(writes.count(), 1)
        saved = self.config.property('profilesJSON')
        studio = next(profile for profile in json.loads(saved)['profiles'] if profile['id'] == 'work')
        self.assertEqual([widget['id'] for widget in studio['widgets'] if widget['visible']],
                         ['pomodoro', 'music', 'clock', 'systemBattery'])
        QTest.keyClick(self.window, Qt.Key_Escape)
        self.settle(lambda: closed.count() == 1)
        self.assertFalse(self.popup.property('visible'))
        self.assertEqual(self.config.property('profilesJSON'), saved)
        self.evaluate('open()', self.popup)
        self.settle(lambda: shown.count() == 2 and self.evaluate('appearance.editing'))
        QTest.qWait(30)
        undo = self.owned_item('appearanceUndo')
        self.assertTrue(undo.property('enabled'))
        undone = QSignalSpy(undo.clicked)
        QTest.mouseClick(self.window, Qt.LeftButton, Qt.NoModifier,
                         undo.mapToScene(undo.boundingRect().center()).toPoint())
        self.assertEqual(undone.count(), 1)
        self.assertEqual(writes.count(), 2)
        self.assertEqual(self.config.property('profilesJSON'), original)
        self.assertFalse(undo.property('enabled'))

    def test_catalog_tab_backtab_return_and_escape_keep_focus_visible_without_writes(self):
        self.initialize()
        self.popup.setProperty('heightBudget', 420)
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        before = self.config.property('profilesJSON')
        saved = self.exported()
        writes = QSignalSpy(self.config.profilesJSONChanged)
        self.open_catalog()
        self.focus(self.owned_item('appearancePresetCatalog-essencial'))
        # Five built-in presets since the macOS-inspired one (ROADMAP C1).
        for index, key in enumerate(['essencial', 'mare', 'estudio', 'jogo', 'macos']):
            if index:
                QTest.keyClick(self.window, Qt.Key_Tab)
            button = self.owned_item('appearancePresetCatalog-' + key)
            self.assertEqual(self.window.activeFocusItem(), button)
            QTest.keyClick(self.window, Qt.Key_Return)
            QTest.qWait(50)
            self.assertTrue(self.evaluate('appearancePreset.hasPreview'))
            self.assertEqual(self.window.activeFocusItem(), button)
            label = self.owned_item('appearancePresetCatalogLabel-' + key)
            self.assertIn('Prévia', label.property('text'))
            self.assertLessEqual(label.property('implicitWidth'), label.width() + 1)
            ring = json.loads(self.evaluate('var outline=background.children.find(item=>item.visible && item.border && item.border.width===2);'
                                            'var p=outline.mapToItem(null,0,0);JSON.stringify({x:p.x,y:p.y,width:outline.width,height:outline.height})', button))
            from PySide6.QtCore import QRectF, QPointF
            bounds = QRectF(ring['x'], ring['y'], ring['width'], ring['height'])
            caption = QRectF(label.mapToScene(QPointF()), label.size())
            parent = button.parentItem()
            while parent:
                if parent.property('clip') and parent.width() > 0 and parent.height() > 0:
                    visible = QRectF(parent.mapToScene(QPointF()), parent.size())
                    self.assertTrue(visible.adjusted(-1, -1, 1, 1).contains(bounds), key)
                    self.assertTrue(visible.adjusted(-1, -1, 1, 1).contains(caption), key)
                parent = parent.parentItem()
            self.assertEqual(self.exported(), saved)
            self.assertEqual(writes.count(), 0)
        QTest.keyClick(self.window, Qt.Key_Tab)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetJSON')
        for key in ['macos', 'jogo', 'estudio', 'mare', 'essencial']:
            QTest.keyClick(self.window, Qt.Key_Backtab)
            self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetCatalog-' + key)
        for _ in range(5):
            QTest.keyClick(self.window, Qt.Key_Tab)
        QTest.keyClick(self.window, Qt.Key_Space)
        QTest.keyClick(self.window, Qt.Key_Tab)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetExport')
        QTest.keyClick(self.window, Qt.Key_Tab)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetOutput')
        QTest.keyClick(self.window, Qt.Key_Tab)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetInput')
        self.owned_item('appearancePresetInput').setProperty('text', '{invalid}')
        QTest.keyClick(self.window, Qt.Key_Tab)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetPreview')
        QTest.keyClick(self.window, Qt.Key_Return)
        self.assertTrue(self.evaluate('appearancePreset.error.length > 0'))
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetInput')
        for name in ['appearancePresetOutput', 'appearancePresetExport', 'appearancePresetJSON', 'appearancePresetCatalog-macos']:
            QTest.keyClick(self.window, Qt.Key_Backtab)
            self.assertEqual(self.window.activeFocusItem().objectName(), name)
        QTest.qWait(50)
        button = self.owned_item('appearancePresetCatalog-macos')
        parent = button.parentItem()
        while parent:
            if parent.property('clip') and parent.width() > 0 and parent.height() > 0:
                visible = QRectF(parent.mapToScene(QPointF()), parent.size())
                self.assertTrue(visible.adjusted(-1, -1, 1, 1).contains(
                    QRectF(button.mapToScene(QPointF()), button.size())))
            parent = parent.parentItem()
        self.assertEqual(writes.count(), 0)
        QTest.keyClick(self.window, Qt.Key_Escape)
        self.settle(lambda: not self.popup.property('visible'))
        self.assertFalse(self.evaluate('appearancePreset.hasPreview'))
        self.assertEqual(self.config.property('profilesJSON'), before)
        self.assertEqual(writes.count(), 0)

    def test_catalog_reentrant_cancel_or_newer_input_cannot_revive_the_old_choice(self):
        self.initialize()
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        before = self.config.property('profilesJSON')
        writes = QSignalSpy(self.config.profilesJSONChanged)
        self.evaluate('appearancePreset.inputTextChanged.connect(function handler(){'
                      'appearancePreset.inputTextChanged.disconnect(handler);appearancePreset.cancel();})')
        self.open_catalog()
        self.focus(self.owned_item('appearancePresetCatalog-essencial'))
        QTest.keyClick(self.window, Qt.Key_Space)
        self.assertFalse(self.evaluate('appearancePreset.hasPreview'))
        self.assertFalse(self.evaluate('appearancePreset.apply()'))
        self.assertNotIn('Em prévia', self.owned_item('appearancePresetCatalogStatus').property('text'))
        self.evaluate('appearancePreset.cancel();appearance.begin()')
        self.evaluate("appearancePreset.inputTextChanged.connect(function handler(){"
                      "appearancePreset.inputTextChanged.disconnect(handler);appearancePreset.setInputText('{newer}');})")
        self.open_catalog()
        self.focus(self.owned_item('appearancePresetCatalog-mare'))
        QTest.keyClick(self.window, Qt.Key_Space)
        self.assertEqual(self.evaluate('appearancePreset.inputText'), '{newer}')
        self.assertFalse(self.evaluate('appearancePreset.hasPreview'))
        self.assertEqual(self.config.property('profilesJSON'), before)
        self.assertEqual(writes.count(), 0)

    def test_catalog_same_text_restored_in_a_new_profile_does_not_preview_the_old_choice(self):
        self.initialize()
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        self.evaluate('appearancePreset.inputTextChanged.connect(function handler(){'
                      'appearancePreset.inputTextChanged.disconnect(handler);const text=appearancePreset.inputText;'
                      'const doc=JSON.parse(configuration.profilesJSON);doc.activeProfileId="personal";'
                      'configuration.profilesJSON=JSON.stringify(doc);appearance.begin();appearancePreset.setInputText(text);})')
        self.open_catalog()
        self.focus(self.owned_item('appearancePresetCatalog-essencial'))
        QTest.keyClick(self.window, Qt.Key_Space)
        self.assertEqual(self.evaluate('profiles.activeProfileId'), 'personal')
        self.assertTrue(self.evaluate('appearancePreset.inputText.length > 0'))
        self.assertFalse(self.evaluate('appearancePreset.hasPreview'))
        self.assertFalse(self.evaluate('appearancePreset.apply()'))

    def test_catalog_same_text_after_revision_change_does_not_preview_the_old_choice(self):
        self.initialize()
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        revision = self.evaluate('profiles.revision')
        self.evaluate('appearancePreset.inputTextChanged.connect(function handler(){'
                      'appearancePreset.inputTextChanged.disconnect(handler);const text=appearancePreset.inputText;'
                      'const doc=JSON.parse(configuration.profilesJSON);doc.profiles[0].name="Revisado";'
                      'configuration.profilesJSON=JSON.stringify(doc);appearance.begin();appearancePreset.setInputText(text);})')
        self.open_catalog()
        self.focus(self.owned_item('appearancePresetCatalog-essencial'))
        QTest.keyClick(self.window, Qt.Key_Space)
        self.assertEqual(self.evaluate('profiles.activeProfileId'), 'work')
        self.assertGreater(self.evaluate('profiles.revision'), revision)
        self.assertTrue(self.evaluate('appearancePreset.inputText.length > 0'))
        self.assertFalse(self.evaluate('appearancePreset.hasPreview'))
        self.assertFalse(self.evaluate('appearancePreset.apply()'))

    def test_catalog_same_text_after_cancel_restart_does_not_revive_the_canceled_choice(self):
        self.initialize()
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        before = self.config.property('profilesJSON')
        revision = self.evaluate('profiles.revision')
        writes = QSignalSpy(self.config.profilesJSONChanged)
        self.evaluate('appearancePreset.inputTextChanged.connect(function handler(){'
                      'appearancePreset.inputTextChanged.disconnect(handler);const text=appearancePreset.inputText;'
                      'appearancePreset.cancel();appearance.begin();appearancePreset.setInputText(text);})')
        self.open_catalog()
        self.focus(self.owned_item('appearancePresetCatalog-essencial'))
        QTest.keyClick(self.window, Qt.Key_Space)
        self.assertEqual(self.evaluate('profiles.activeProfileId'), 'work')
        self.assertEqual(self.evaluate('profiles.revision'), revision)
        self.assertTrue(self.evaluate('appearancePreset.inputText.length > 0'))
        self.assertFalse(self.evaluate('appearancePreset.hasPreview'))
        self.assertFalse(self.evaluate('appearancePreset.apply()'))
        self.assertEqual(self.config.property('profilesJSON'), before)
        self.assertEqual(writes.count(), 0)

    def test_catalog_busy_choice_is_refused_and_legacy_link_does_not_initialize_profiles(self):
        before = self.config.property('profilesJSON')
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        for key in ['essencial', 'mare', 'estudio', 'jogo']:
            self.assertFalse(self.owned_item('appearancePresetCatalog-' + key).property('enabled'))
        self.focus(self.owned_item('appearancePresetCatalogProfiles'))
        QTest.keyClick(self.window, Qt.Key_Space)
        self.assertEqual(self.owned_item('settingsTabs').property('currentIndex'), 2)
        self.assertEqual(self.config.property('profilesJSON'), before)
        self.assertFalse(self.evaluate('profiles.initialized'))
        self.initialize()
        self.owned_item('settingsTabs').setProperty('currentIndex', 0)
        self.evaluate('appearance.begin()')
        self.open_catalog()
        self.focus(self.owned_item('appearancePresetCatalog-essencial'))
        QTest.keyClick(self.window, Qt.Key_Return)
        attempts = []
        def newer_choice():
            button = self.owned_item('appearancePresetCatalog-mare')
            attempts.append((self.evaluate('appearancePreset.busy'), button.property('enabled')))
            self.evaluate('clicked()', button)
        self.config.profilesJSONChanged.connect(newer_choice)
        self.assertTrue(self.evaluate('appearancePreset.apply()'))
        self.assertEqual(attempts, [(True, False)])
        saved = json.loads(self.config.property('profilesJSON'))
        work = next(p for p in saved['profiles'] if p['id'] == 'work')
        self.assertEqual(json.loads(work['appearance']['appearanceJSON'])['baseTheme'], 'paper')
        self.assertFalse(self.evaluate('appearancePreset.hasPreview'))

    def test_reentrant_input_edit_remains_pending_and_cannot_apply_old_preview(self):
        self.initialize()
        self.evaluate('appearance.begin()')
        data = self.candidate()
        before = self.config.property('profilesJSON')
        self.evaluate("appearance.draftChanged.connect(function handler() { appearance.draftChanged.disconnect(handler); appearancePreset.setInputText('{invalid}'); })")
        self.evaluate('appearancePreset.setInputText(' + json.dumps(json.dumps(data)) + ')')
        self.assertFalse(self.evaluate('appearancePreset.previewImport()'))
        self.assertEqual(self.evaluate('appearancePreset.inputText'), '{invalid}')
        self.assertFalse(self.evaluate('appearancePreset.canApply'))
        self.assertFalse(self.evaluate('appearancePreset.apply()'))
        self.assertEqual(self.config.property('profilesJSON'), before)

    def test_export_saved_ignores_draft_and_rejects_corrupted_saved_profile(self):
        self.initialize()
        self.evaluate('appearance.begin()')
        saved = self.exported()
        self.evaluate("appearance.setToken('radius', 11)")
        self.assertEqual(self.exported(), saved)
        self.config.setProperty('profilesJSON', '{"formatVersion":"future"}')
        raw = self.config.property('profilesJSON')
        self.assertFalse(self.evaluate('appearancePreset.exportSaved()'))
        self.assertEqual(self.config.property('profilesJSON'), raw)

    def test_invalid_import_keeps_good_preview_and_clear_recovers_without_writing(self):
        self.initialize()
        self.evaluate('appearance.begin()')
        data = self.candidate()
        self.preview(data)
        before = self.config.property('profilesJSON')
        self.evaluate("appearancePreset.setInputText('{bad}')")
        self.assertFalse(self.evaluate('appearancePreset.previewImport()'))
        self.assertEqual(self.evaluate('appearance.effective.tokens.radius'), 8)
        self.assertEqual(json.loads(self.evaluate('JSON.stringify(displayWidgets)')), data['widgets'])
        self.assertFalse(self.evaluate('appearancePreset.canApply'))
        self.assertFalse(self.evaluate('appearancePreset.apply()'))
        self.assertEqual(self.config.property('profilesJSON'), before)
        self.evaluate('appearancePreset.clearInput()')
        self.assertTrue(self.evaluate('appearancePreset.canApply'))
        self.assertTrue(self.evaluate('appearancePreset.apply()'))

    def test_external_revision_revokes_preview_and_newer_widget_edit_revokes_undo(self):
        self.initialize()
        self.evaluate('appearance.begin()')
        data = self.candidate()
        self.preview(data)
        self.assertTrue(self.command('commitPresentation', {'calendarEvents': True}))
        saved = self.config.property('profilesJSON')
        self.assertFalse(self.evaluate('appearancePreset.hasPreview'))
        self.assertFalse(self.evaluate('appearancePreset.apply()'))
        self.assertEqual(self.config.property('profilesJSON'), saved)
        self.evaluate('appearancePreset.clearInput()')
        self.preview(data)
        self.assertTrue(self.evaluate('appearancePreset.apply()'))
        widgets = data['widgets'][:]
        widgets[1] = dict(widgets[1], visible=not widgets[1]['visible'])
        self.assertTrue(self.command('commitPresentation', {'widgets': widgets}))
        newer = self.config.property('profilesJSON')
        self.assertFalse(self.evaluate('appearancePreset.canUndo'))
        self.assertFalse(self.evaluate('appearancePreset.undo()'))
        self.assertEqual(self.config.property('profilesJSON'), newer)

    def test_reentrant_cancel_during_commit_cannot_publish_undo_or_confirm_old_intent(self):
        self.initialize()
        self.evaluate('appearance.begin()')
        self.preview(self.candidate())
        writes = QSignalSpy(self.config.profilesJSONChanged)
        self.evaluate("configuration.profilesJSONChanged.connect(function handler() { configuration.profilesJSONChanged.disconnect(handler); appearancePreset.cancel(); })")
        self.assertFalse(self.evaluate('appearancePreset.apply()'))
        self.assertEqual(writes.count(), 1)
        self.assertFalse(self.evaluate('appearancePreset.canUndo'))
        self.assertFalse(self.evaluate('appearancePreset.hasPreview'))

    def test_reentrant_newer_edit_during_apply_finalization_cannot_be_undone(self):
        self.initialize()
        self.evaluate('appearance.begin()')
        self.preview(self.candidate())
        self.evaluate("appearance.draftChanged.connect(function handler() { appearance.draftChanged.disconnect(handler); profiles.commitPresentation({calendarEvents:true},profiles.activeProfileId,profiles.revision); })")
        self.assertFalse(self.evaluate('appearancePreset.apply()'))
        saved = self.config.property('profilesJSON')
        self.assertTrue(self.evaluate('presentation.calendarEvents'))
        self.assertFalse(self.evaluate('appearancePreset.canUndo'))
        self.assertFalse(self.evaluate('appearancePreset.undo()'))
        self.assertEqual(self.config.property('profilesJSON'), saved)

    def test_legacy_export_guides_to_existing_profile_creation_without_migration(self):
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        before = self.config.property('profilesJSON')
        data = self.exported()
        self.evaluate('appearancePreset.setInputText(' + json.dumps(json.dumps(data)) + ')')
        self.assertFalse(self.evaluate('appearancePreset.previewImport()'))
        self.assertEqual(self.config.property('profilesJSON'), before)
        self.evaluate('appearancePreset.clearInput()')
        self.open_catalog()
        disclosure = self.owned_item('appearancePresetJSON')
        disclosure.setProperty('checked', True)
        link = self.owned_item('appearancePresetProfiles')
        self.focus(link)
        QTest.keyClick(self.window, Qt.Key_Space)
        self.assertEqual(self.owned_item('settingsTabs').property('currentIndex'), 2)
        initialize = self.owned_item('profileInitialize')
        self.assertTrue(initialize.property('enabled'))
        self.focus(initialize)
        QTest.keyClick(self.window, Qt.Key_Space)
        self.assertTrue(self.evaluate('profiles.initialized'))
        self.assertEqual(self.evaluate('profiles.activeProfileId'), 'legacy')

    def test_reentrant_token_edit_during_preview_preserves_newer_draft(self):
        self.initialize()
        self.evaluate('appearance.begin()')
        data = self.candidate()
        before = self.config.property('profilesJSON')
        self.evaluate("appearance.draftChanged.connect(function handler() { appearance.draftChanged.disconnect(handler); appearance.setToken('radius',17); })")
        self.evaluate('appearancePreset.setInputText(' + json.dumps(json.dumps(data)) + ')')
        self.assertFalse(self.evaluate('appearancePreset.previewImport()'))
        self.assertEqual(self.evaluate('appearance.draft.tokens.radius'), 17)
        self.assertEqual(self.evaluate('appearance.effective.tokens.radius'), 17)
        self.assertFalse(self.evaluate('appearancePreset.canApply'))
        self.assertEqual(self.config.property('profilesJSON'), before)
        self.evaluate('appearancePreset.clearInput()')
        self.assertTrue(self.evaluate('appearance.apply()'))
        self.assertEqual(self.evaluate('appearance.active.tokens.radius'), 17)

    def test_reentrant_scope_change_while_clearing_preview_cannot_receive_old_undo(self):
        self.initialize()
        self.evaluate('appearance.begin()')
        self.preview(self.candidate())
        self.evaluate("appearancePreset.inputTextChanged.connect(function handler() { if (appearancePreset.inputText.length) return; appearancePreset.inputTextChanged.disconnect(handler); const doc=JSON.parse(configuration.profilesJSON); doc.activeProfileId='personal'; configuration.profilesJSON=JSON.stringify(doc); })")
        self.assertFalse(self.evaluate('appearancePreset.apply()'))
        self.assertEqual(self.evaluate('profiles.activeProfileId'), 'personal')
        saved = self.config.property('profilesJSON')
        self.assertFalse(self.evaluate('appearancePreset.canUndo'))
        self.assertFalse(self.evaluate('appearancePreset.undo()'))
        self.assertEqual(self.config.property('profilesJSON'), saved)

    def test_keyboard_can_reach_export_and_select_output_before_import(self):
        self.initialize()
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        self.open_catalog()
        disclosure = self.owned_item('appearancePresetJSON')
        disclosure.setProperty('checked', True)
        self.focus(disclosure)
        QTest.keyClick(self.window, Qt.Key_Tab)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetExport')
        QTest.keyClick(self.window, Qt.Key_Space)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetOutput')
        QTest.keyClick(self.window, Qt.Key_A, Qt.ControlModifier)
        output = self.owned_item('appearancePresetOutput')
        self.assertEqual(output.property('selectedText'), self.evaluate('appearancePreset.exportText'))
        QTest.keyClick(self.window, Qt.Key_Tab)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetInput')
        QTest.keyClick(self.window, Qt.Key_Backtab)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetOutput')

    def test_empty_import_input_tab_leaves_for_enabled_action(self):
        self.initialize()
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        self.open_catalog()
        self.owned_item('appearancePresetJSON').setProperty('checked', True)
        field = self.owned_item('appearancePresetInput')
        self.focus(field)
        self.assertEqual(field.property('text'), '')
        QTest.keyClick(self.window, Qt.Key_Tab)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetClear')
        QTest.keyClick(self.window, Qt.Key_Backtab)
        self.assertEqual(self.window.activeFocusItem(), field)
        self.evaluate('appearancePreset.setInputText(' + json.dumps(json.dumps(self.candidate())) + ')')
        QTest.keyClick(self.window, Qt.Key_Tab)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetPreview')
        QTest.keyClick(self.window, Qt.Key_Tab)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetClear')
        QTest.keyClick(self.window, Qt.Key_Backtab)
        self.assertEqual(self.window.activeFocusItem().objectName(), 'appearancePresetPreview')

    def test_preview_status_keeps_focused_button_inside_scroll_viewport(self):
        self.initialize()
        self.popup.setProperty('heightBudget', 420)
        self.evaluate('open()', self.popup)
        QTest.qWait(30)
        self.open_catalog()
        self.owned_item('appearancePresetJSON').setProperty('checked', True)
        self.evaluate('appearancePreset.setInputText(' + json.dumps(json.dumps(self.candidate())) + ')')
        button = self.owned_item('appearancePresetPreview')
        self.focus(button)
        QTest.keyClick(self.window, Qt.Key_Return)
        QTest.qWait(50)
        viewport = button.parentItem()
        while viewport is not None and viewport.property('contentY') is None:
            viewport = viewport.parentItem()
        self.assertIsNotNone(viewport)
        from PySide6.QtCore import QPointF
        point = button.mapToItem(viewport, QPointF(0, 0))
        self.assertGreaterEqual(point.y(), 0)
        self.assertLessEqual(point.y() + button.height(), viewport.height() + 1)
        self.assertEqual(self.window.activeFocusItem(), button)
        ring = json.loads(self.evaluate("var outline = background.children.find(item => item.visible && item.border && item.border.width === 2); var p = outline.mapToItem(null, 0, 0); JSON.stringify({y:p.y,height:outline.height})", button))
        viewport_top = viewport.mapToScene(QPointF(0, 0)).y()
        self.assertGreaterEqual(ring['y'], viewport_top)
        self.assertLessEqual(ring['y'] + ring['height'], viewport_top + viewport.height() + 1)

    def test_applied_preset_reloads_and_export_contains_no_profile_data(self):
        self.initialize()
        self.evaluate('appearance.begin()')
        before_timer = {key: self.config.property(key) for key in ('timerDeadline', 'timerRemaining', 'timerBreak', 'completedFocus')}
        contexts = self.config.property('contextsJSON')
        data = self.candidate()
        raw = self.evaluate('appearancePreset.exportText')
        for excluded in ('launchers', 'applications:', 'calendarEvents', 'currentDesktopOnly', 'showAudioHud', 'timerDeadline', 'activeProfileId', 'Trabalho', 'contextsJSON'):
            self.assertNotIn(excluded, raw)
        self.preview(data)
        self.assertTrue(self.evaluate('appearancePreset.apply()'))
        saved = self.config.property('profilesJSON')
        self.evaluate('recreateState()')
        state = self.window.findChild(QObject, 'reloadedProfiles')
        self.assertIsNotNone(state)
        reloaded = json.loads(self.evaluate('JSON.stringify(effective)', state))
        self.assertEqual(reloaded['widgets'], data['widgets'])
        self.assertEqual(json.loads(reloaded['appearance']['appearanceJSON']),
                         dict(data['appearance'], formatVersion='0.1-experimental'))
        self.assertEqual(self.config.property('profilesJSON'), saved)
        self.assertEqual(self.config.property('contextsJSON'), contexts)
        for key, value in before_timer.items():
            self.assertEqual(self.config.property(key), value)

    def test_cancel_during_profile_error_clear_blocks_apply_before_any_write(self):
        self.initialize()
        self.evaluate('appearance.begin()')
        self.preview(self.candidate())
        self.assertFalse(self.command('commitPresentation', {'unknown': 'synthetic'}))
        saved = self.config.property('profilesJSON')
        writes = QSignalSpy(self.config.profilesJSONChanged)
        self.evaluate("profiles.errorChanged.connect(function handler() { if (profiles.error.length) return; profiles.errorChanged.disconnect(handler); appearancePreset.cancel(); })")
        self.assertFalse(self.evaluate('appearancePreset.apply()'))
        self.assertEqual(writes.count(), 0)
        self.assertEqual(self.config.property('profilesJSON'), saved)
        self.assertFalse(self.evaluate('appearancePreset.hasPreview'))

    def test_cancel_during_profile_error_clear_blocks_undo_before_any_write(self):
        self.initialize()
        self.evaluate('appearance.begin()')
        self.preview(self.candidate())
        self.assertTrue(self.evaluate('appearancePreset.apply()'))
        self.assertFalse(self.command('commitPresentation', {'unknown': 'synthetic'}))
        saved = self.config.property('profilesJSON')
        writes = QSignalSpy(self.config.profilesJSONChanged)
        self.evaluate("profiles.errorChanged.connect(function handler() { if (profiles.error.length) return; profiles.errorChanged.disconnect(handler); appearancePreset.cancel(); })")
        self.assertFalse(self.evaluate('appearancePreset.undo()'))
        self.assertEqual(writes.count(), 0)
        self.assertEqual(self.config.property('profilesJSON'), saved)

    def test_profile_writer_continuation_is_strict_and_preserves_legacy_contract(self):
        self.initialize()
        saved = self.config.property('profilesJSON')
        writes = QSignalSpy(self.config.profilesJSONChanged)
        for callback in ('null', 'false', "'invalid'", '() => false', '() => 1', '() => { throw new Error("synthetic"); }'):
            with self.subTest(callback=callback):
                self.assertFalse(self.evaluate('profiles.commitPresentation({calendarEvents:true},profiles.activeProfileId,profiles.revision,' + callback + ')'))
                self.assertEqual(self.config.property('profilesJSON'), saved)
                self.assertEqual(writes.count(), 0)
        self.assertTrue(self.evaluate('profiles.commitPresentation({calendarEvents:true},profiles.activeProfileId,profiles.revision,() => true)'))
        self.assertEqual(writes.count(), 1)
        self.assertTrue(self.command('select', 'legacy'))
        saved = self.config.property('profilesJSON')
        self.assertFalse(self.evaluate('profiles.commitPresentation({calendarEvents:true},profiles.activeProfileId,profiles.revision,() => true)'))
        self.assertEqual(self.config.property('profilesJSON'), saved)
        self.assertFalse(self.config.property('calendarEvents'))
        self.assertTrue(self.command('commitPresentation', {'calendarEvents': True}))
        self.assertTrue(self.config.property('calendarEvents'))
