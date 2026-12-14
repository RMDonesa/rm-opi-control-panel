"""Unit tests for CCTV person/motion alarm clients and manager."""

import datetime
import json
import os
import tempfile
import unittest

import cctv_alarm
import cctv_clients


class TestScheduleAndParsers(unittest.TestCase):
    def test_manual_modes(self):
        self.assertTrue(cctv_alarm.is_armed_now({"mode": "armed"}))
        self.assertFalse(cctv_alarm.is_armed_now({"mode": "disarmed"}))

    def test_overnight_schedule_wrap(self):
        cfg = {"mode": "schedule", "schedule_start": "22:00", "schedule_end": "06:00"}
        self.assertTrue(cctv_alarm.is_armed_now(cfg, datetime.datetime(2026, 12, 9, 22, 0)))
        self.assertTrue(cctv_alarm.is_armed_now(cfg, datetime.datetime(2026, 12, 10, 2, 30)))
        self.assertFalse(cctv_alarm.is_armed_now(cfg, datetime.datetime(2026, 12, 10, 6, 0)))
        self.assertFalse(cctv_alarm.is_armed_now(cfg, datetime.datetime(2026, 12, 10, 14, 15)))

    def test_per_camera_multiple_windows_and_methods(self):
        cfg = {
            "mode": "schedule",
            "schedules": [
                {"camera": "cam_49", "start": "08:00", "end": "12:00", "methods": ["telegram"]},
                {"camera": "cam_49", "start": "13:00", "end": "17:00", "methods": ["pushover", "telegram"]},
                {"camera": "all", "start": "22:00", "end": "06:00", "methods": ["tts", "telegram"]},
                {"camera": "cam_91", "start": "23:00", "end": "05:00", "methods": ["pushover"]},
            ],
        }
        # Morning: only cam_49 armed, telegram only
        t_morning = datetime.datetime(2026, 12, 10, 9, 30)
        self.assertEqual(cctv_alarm.get_active_methods(cfg, "cam_49", t_morning), ["telegram"])
        self.assertEqual(cctv_alarm.get_active_methods(cfg, "cam_54", t_morning), [])
        self.assertTrue(cctv_alarm.is_armed_now(cfg, t_morning, cam_id="cam_49"))
        self.assertFalse(cctv_alarm.is_armed_now(cfg, t_morning, cam_id="cam_54"))

        # Lunch gap: neither armed
        t_lunch = datetime.datetime(2026, 12, 10, 12, 30)
        self.assertEqual(cctv_alarm.get_active_methods(cfg, "cam_49", t_lunch), [])

        # Afternoon: cam_49 second window with pushover + telegram
        t_afternoon = datetime.datetime(2026, 12, 10, 15, 0)
        self.assertEqual(cctv_alarm.get_active_methods(cfg, "cam_49", t_afternoon), ["pushover", "telegram"])

        # Late night overlap: cam_91 merges "all" + "cam_91" rows cleanly
        t_night = datetime.datetime(2026, 12, 10, 1, 0)
        self.assertEqual(cctv_alarm.get_active_methods(cfg, "cam_49", t_night), ["tts", "telegram"])
        self.assertEqual(cctv_alarm.get_active_methods(cfg, "cam_91", t_night), ["tts", "pushover", "telegram"])

    def test_dvrip_classification(self):
        self.assertEqual(cctv_clients.classify_dvrip_event("HumanPedestrian", {}), "human")
        self.assertEqual(cctv_clients.classify_dvrip_event("AppEventHumanDetectAlarm", {}), "human")
        self.assertEqual(cctv_clients.classify_dvrip_event("VideoMotion", {"Descrip": "HumanDetect"}), "human")
        self.assertEqual(cctv_clients.classify_dvrip_event("VideoMotion", {"Channel": 0}), "motion")

    def test_onvif_event_parsing(self):
        xml_people = (
            '<tt:Data>'
            '<tt:SimpleItem Name="IsMotion" Value="true"/>'
            '<tt:SimpleItem Name="IsPeople" Value="true"/>'
            '</tt:Data>'
        )
        self.assertEqual(cctv_clients.parse_onvif_events(xml_people), [("human", "IsPeople")])

        xml_motion_only = (
            '<tt:Data>'
            '<tt:SimpleItem Name="IsPeople" Value="false"/>'
            '<tt:SimpleItem Name="IsMotion" Value="true"/>'
            '</tt:Data>'
        )
        self.assertEqual(cctv_clients.parse_onvif_events(xml_motion_only), [("motion", "IsMotion")])

        xml_idle = '<tt:SimpleItem Name="IsMotion" Value="false"/>'
        self.assertEqual(cctv_clients.parse_onvif_events(xml_idle), [])

        # Tapo gSOAP serializes Value before Name inside full SOAP NotificationMessage
        tapo_gsoap_people = (
            '<SOAP-ENV:Envelope xmlns:SOAP-ENV="http://www.w3.org/2003/05/soap-envelope" '
            'xmlns:wsnt="http://docs.oasis-open.org/wsn/b-2" '
            'xmlns:tt="http://www.onvif.org/ver10/schema" '
            'xmlns:tev="http://www.onvif.org/ver10/events/wsdl">'
            '<SOAP-ENV:Body><tev:PullMessagesResponse>'
            '<wsnt:NotificationMessage>'
            '<wsnt:Topic>tns1:RuleEngine/PeopleDetector/People</wsnt:Topic>'
            '<wsnt:Message><tt:Message><tt:Data>'
            '<tt:SimpleItem Value="true" Name="IsPeople"/>'
            '</tt:Data></tt:Message></wsnt:Message>'
            '</wsnt:NotificationMessage>'
            '</tev:PullMessagesResponse></SOAP-ENV:Body></SOAP-ENV:Envelope>'
        )
        self.assertEqual(cctv_clients.parse_onvif_events(tapo_gsoap_people), [("human", "IsPeople")])

        tapo_gsoap_topic_state = (
            '<SOAP-ENV:Envelope xmlns:SOAP-ENV="http://www.w3.org/2003/05/soap-envelope" '
            'xmlns:wsnt="http://docs.oasis-open.org/wsn/b-2" '
            'xmlns:tt="http://www.onvif.org/ver10/schema">'
            '<SOAP-ENV:Body><wsnt:NotificationMessage>'
            '<wsnt:Topic>tns1:RuleEngine/TPSmartEventDetector/TPSmartEvent</wsnt:Topic>'
            '<wsnt:Message><tt:Message><tt:Data>'
            '<tt:SimpleItem Value="true" Name="State"/>'
            '</tt:Data></tt:Message></wsnt:Message>'
            '</wsnt:NotificationMessage></SOAP-ENV:Body></SOAP-ENV:Envelope>'
        )
        self.assertEqual(cctv_clients.parse_onvif_events(tapo_gsoap_topic_state), [("human", "State")])

        # Fragment with reversed Value/Name order also works via fallback
        self.assertEqual(
            cctv_clients.parse_onvif_events('<tt:SimpleItem Value="true" Name="IsMotion"/>'),
            [("motion", "IsMotion")],
        )

    def test_sofia_hash_length_and_determinism(self):
        h1 = cctv_clients.sofia_hash("testpass")
        h2 = cctv_clients.sofia_hash("testpass")
        self.assertEqual(len(h1), 8)
        self.assertEqual(h1, h2)

    def test_parse_go2rtc_streams_path_and_userinfo(self):
        fake_userinfo_url = "onvif://" + "testuser" + ":" + "dummy123" + "@10.0.100.54:8899?subtype=0"
        sample = {
            "cam_49_high": {"producers": [{"url": "onvif://testuser@10.0.100.49:8899?subtype=0"}]},
            "cam_49_low": {"producers": [
                {"url": "rtsp://10.0.100.49:554/user=testuser_password=dummy456_channel=0_stream=1.sdp"},
                {"url": "rtsp://127.0.0.1:8556/cam_49_low"},
            ]},
            "cam_54_high": {"producers": [{"url": fake_userinfo_url}]},
        }
        creds = cctv_clients._parse_go2rtc_streams(sample)
        self.assertEqual(creds["cam_49"], ("testuser", "dummy456", True))
        self.assertEqual(creds["cam_54"], ("testuser", "dummy123", True))


class TestCctvAlarmManager(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.cfg_path = os.path.join(self.tmpdir.name, "cctv_alarm.json")
        self.spoken = []
        self.pushed = []
        self.telegrams = []
        self.mgr = cctv_alarm.CctvAlarmManager(
            config_path=self.cfg_path,
            say_fn=lambda text, use_tts_volume=False, voice=None: self.spoken.append((text, use_tts_volume, voice)),
            pushover_fn=lambda title, msg, priority=0: (self.pushed.append((title, msg, priority)), (True, "Sent"))[1],
            telegram_fn=lambda title, msg, cam_id=None: (self.telegrams.append((title, msg, cam_id)), (True, "Sent"))[1],
        )

    def tearDown(self):
        self.mgr.stop()
        self.tmpdir.cleanup()

    def test_disarmed_records_but_does_not_speak(self):
        act = self.mgr.handle_camera_event("cam_49", "human", "HumanPedestrian")
        self.assertEqual(act, "disarmed")
        self.assertEqual(len(self.spoken), 0)
        self.assertEqual(len(self.mgr.get_status()["recent_events"]), 1)

    def test_armed_manual_methods_filter_and_cooldown(self):
        self.mgr.update_config({
            "mode": "armed",
            "manual_methods": ["tts", "pushover", "telegram"],
            "filter_mode": "human",
            "cooldown_sec": 60,
            "tts_voice": "fil-PH-BlessicaNeural",
            "tts_template": "May tao sa {camera}.",
            "cameras": {"cam_49": {"name": "Front Gate", "enabled": True}},
        })
        self.assertEqual(self.mgr.handle_camera_event("cam_49", "motion", "VideoMotion"), "filtered")
        self.assertEqual(len(self.spoken), 0)

        self.assertEqual(self.mgr.handle_camera_event("cam_49", "human", "HumanPedestrian"), "alarmed")
        self.assertEqual(self.spoken, [("May tao sa Front Gate.", True, "fil-PH-BlessicaNeural")])
        self.assertEqual(len(self.pushed), 1)
        self.assertEqual(len(self.telegrams), 1)

        self.assertEqual(self.mgr.handle_camera_event("cam_49", "human", "HumanPedestrian"), "cooldown")
        self.assertEqual(len(self.spoken), 1)

    def test_per_camera_schedule_dispatches_selected_channel_only(self):
        self.mgr.update_config({
            "mode": "schedule",
            "schedules": [
                {"camera": "cam_49", "start": "09:00", "end": "11:00", "methods": ["telegram"]},
                {"camera": "cam_91", "start": "09:00", "end": "11:00", "methods": ["tts"]},
            ],
            "cameras": {
                "cam_49": {"name": "Gate", "enabled": True},
                "cam_54": {"name": "Garage", "enabled": True},
                "cam_91": {"name": "Porch", "enabled": True},
            },
        })
        at_10am = datetime.datetime(2026, 12, 10, 10, 0)
        # cam_49 fires ONLY Telegram (with cam_id for snapshot)
        self.assertEqual(self.mgr.handle_camera_event("cam_49", "human", "HumanPedestrian", now=at_10am), "alarmed")
        self.assertEqual(len(self.telegrams), 1)
        self.assertEqual(self.telegrams[0][2], "cam_49")
        self.assertEqual(len(self.spoken), 0)
        self.assertEqual(len(self.pushed), 0)
        # cam_54 has no schedule at 10am -> disarmed
        self.assertEqual(self.mgr.handle_camera_event("cam_54", "human", "HumanPedestrian", now=at_10am), "disarmed")
        # cam_91 fires ONLY TTS
        self.assertEqual(self.mgr.handle_camera_event("cam_91", "human", "IsPeople", now=at_10am), "alarmed")
        self.assertEqual(len(self.spoken), 1)
        self.assertEqual(len(self.telegrams), 1)

    def test_legacy_config_migration(self):
        with open(self.cfg_path, "w", encoding="utf-8") as fh:
            json.dump({
                "mode": "schedule",
                "schedule_start": "23:15",
                "schedule_end": "05:30",
                "pushover_enabled": True,
            }, fh)
        mgr2 = cctv_alarm.CctvAlarmManager(config_path=self.cfg_path, say_fn=lambda *a, **k: None)
        st = mgr2.get_status()
        self.assertEqual(st["schedules"], [{
            "camera": "all", "start": "23:15", "end": "05:30", "methods": ["tts", "pushover"],
        }])
        self.assertEqual(st["manual_methods"], ["tts", "pushover"])

    def test_config_persists_across_reload(self):
        self.mgr.update_config({
            "mode": "schedule",
            "schedules": [
                {"camera": "cam_91", "start": "08:00", "end": "12:00", "methods": ["telegram"]},
                {"camera": "cam_91", "start": "22:00", "end": "06:00", "methods": ["tts", "telegram"]},
            ],
            "manual_methods": ["tts", "telegram"],
            "tts_voice": "en-US-AndrewMultilingualNeural",
            "cameras": {"cam_91": {"name": "Porch Tapo", "enabled": True}},
        })
        mgr2 = cctv_alarm.CctvAlarmManager(config_path=self.cfg_path, say_fn=lambda *a, **k: None)
        st = mgr2.get_status()
        self.assertEqual(st["mode"], "schedule")
        self.assertEqual(len(st["schedules"]), 2)
        self.assertEqual(st["schedules"][0]["methods"], ["telegram"])
        self.assertEqual(st["manual_methods"], ["tts", "telegram"])
        self.assertEqual(st["tts_voice"], "en-US-AndrewMultilingualNeural")
        self.assertEqual(st["cameras"]["cam_91"]["name"], "Porch Tapo")

    def test_manual_channel_tests(self):
        msg = self.mgr.trigger_test(
            cam_id="cam_91",
            method="tts",
            voice_override="en-US-EmmaMultilingualNeural",
            template_override="Warning: {event} at {camera}!",
        )
        self.assertEqual(msg, "Warning: Person at Camera 91!")
        self.assertEqual(self.spoken[-1], ("Warning: Person at Camera 91!", True, "en-US-EmmaMultilingualNeural"))

        self.mgr.trigger_test(cam_id="cam_49", method="telegram")
        self.assertEqual(len(self.telegrams), 1)
        self.assertEqual(self.telegrams[0][2], "cam_49")

        self.mgr.trigger_test(cam_id="cam_49", method="pushover")
        self.assertEqual(len(self.pushed), 1)

    def test_unconfigured_telegram_test_raises(self):
        mgr_err = cctv_alarm.CctvAlarmManager(
            config_path=self.cfg_path,
            say_fn=lambda *a, **k: None,
            telegram_fn=lambda t, m, cam_id=None: (False, "Missing Telegram keys"),
        )
        with self.assertRaises(RuntimeError):
            mgr_err.trigger_test(cam_id="cam_49", method="telegram")

    def test_voice_cache_prewarms_on_rename_or_voice_change(self):
        prewarmed = []
        mgr = cctv_alarm.CctvAlarmManager(
            config_path=self.cfg_path,
            say_fn=lambda *a, **k: None,
            prewarm_fn=lambda phrases, voice: prewarmed.append((list(phrases), voice)),
        )
        # Updating cooldown only should NOT trigger unnecessary voice prewarm
        mgr.update_config({"cooldown_sec": 45})
        self.assertEqual(len(prewarmed), 0)

        # Renaming a camera triggers prewarm with the new camera name
        mgr.update_config({"cameras": {"cam_91": {"name": "Front Porch", "enabled": True}}})
        self.assertEqual(len(prewarmed), 1)
        self.assertIn("Alert! Person detected at Front Porch.", prewarmed[-1][0])

        # Changing voice or template triggers prewarm with new voice
        mgr.update_config({"tts_voice": "fil-PH-BlessicaNeural", "tts_template": "May tao sa {camera}."})
        self.assertEqual(len(prewarmed), 2)
        self.assertEqual(prewarmed[-1][1], "fil-PH-BlessicaNeural")
        self.assertIn("May tao sa Front Porch.", prewarmed[-1][0])

    def test_per_camera_filter_override_and_motion_cache(self):
        self.mgr.update_config({
            "mode": "armed",
            "manual_methods": ["tts", "telegram"],
            "filter_mode": "human",
            "cameras": {
                "cam_49": {"name": "Gate", "enabled": True, "filter_mode": "default"},
                "cam_91": {"name": "Living Room", "enabled": True, "filter_mode": "all"},
            },
        })
        # cam_49 follows global 'human' -> motion is filtered
        self.assertEqual(self.mgr.handle_camera_event("cam_49", "motion", "VideoMotion"), "filtered")
        # cam_91 overrides to 'all' -> Tapo IsMotion alarms cleanly
        self.assertEqual(self.mgr.handle_camera_event("cam_91", "motion", "IsMotion"), "alarmed")
        self.assertEqual(len(self.spoken), 1)
        self.assertEqual(len(self.telegrams), 1)

        # TTS cache builder includes Motion for cam_91 but only Person for cam_49
        phrases = cctv_alarm.build_cache_phrases(self.mgr.get_status())
        self.assertIn("Alert! Motion detected at Living Room.", phrases)
        self.assertNotIn("Alert! Motion detected at Gate.", phrases)

    def test_status_for_role_redacts_admin_settings_for_members(self):
        self.mgr.update_config({
            "mode": "schedule",
            "schedules": [{"camera": "cam_49", "start": "22:00", "end": "06:00", "methods": ["tts", "telegram"]}],
            "tts_template": "Secret template {camera}",
            "cameras": {"cam_49": {"name": "Gate", "enabled": True}},
        })
        raw = self.mgr.get_status()

        admin_view = cctv_alarm.status_for_role(raw, is_admin=True)
        self.assertTrue(admin_view["is_admin"])
        self.assertIn("schedules", admin_view)
        self.assertIn("tts_template", admin_view)
        self.assertIn("channels", admin_view)
        self.assertIn("recent_events", admin_view)

        member_view = cctv_alarm.status_for_role(raw, is_admin=False)
        self.assertFalse(member_view["is_admin"])
        self.assertEqual(member_view["mode"], "schedule")
        self.assertEqual(member_view["schedule_count"], 1)
        self.assertIn("cam_49", member_view["cameras"])
        self.assertEqual(member_view["cameras"]["cam_49"]["name"], "Gate")
        for admin_key in ("schedules", "tts_template", "tts_voice", "channels", "recent_events", "voices", "manual_methods", "cooldown_sec"):
            self.assertNotIn(admin_key, member_view)


class TestNtfyMethod(unittest.TestCase):
    def test_alarm_and_test_button_use_ntfy(self):
        sent = []
        with tempfile.TemporaryDirectory() as tmp:
            mgr = cctv_alarm.CctvAlarmManager(
                config_path=os.path.join(tmp, "c.json"), say_fn=lambda *a, **k: None,
                ntfy_fn=lambda title, text, cam_id=None: (sent.append((title, cam_id)), (len(sent) < 3, "down"))[1])
            mgr._dispatch_remote("cam_54", "Person", ["ntfy"])
            mgr.trigger_test("cam_49", "ntfy")
            self.assertEqual(sent, [("CCTV Alert", "cam_54"), ("CCTV Alert (Test)", "cam_49")])
            with self.assertRaises(RuntimeError):
                mgr.trigger_test("cam_49", "ntfy")


if __name__ == "__main__":
    unittest.main()
