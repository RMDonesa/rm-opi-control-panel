"""Schedule expansion and grouping for the medication reminder (med_reminder/schedule.py)."""
import os
import sys
import unittest
from datetime import date, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from med_reminder import schedule as s  # noqa: E402

ANCHORS = {"breakfast": "07:00", "lunch": "12:00", "dinner": "18:00", "bedtime": "21:30"}
DAY = date(2026, 12, 16)  # a Wednesday


def med(mid, **kw):
    base = {"id": mid, "active": 1, "is_prn": 0, "start_date": "2026-12-01", "end_date": None,
            "meal_rule": "none", "meal_offset_min": 30}
    base.update(kw)
    return base


class PresetTests(unittest.TestCase):
    def test_tid_uses_three_meals(self):
        rows = s.preset_schedules("TID")
        self.assertEqual([r["anchor_key"] for r in rows], ["breakfast", "lunch", "dinner"])

    def test_interval_and_prn(self):
        self.assertEqual(s.preset_schedules("Q8H", first_time="06:00")[0]["every_h"], 8)
        self.assertEqual(s.preset_schedules("PRN"), [])

    def test_custom_needs_a_time_and_checks_format(self):
        with self.assertRaises(ValueError):
            s.preset_schedules("CUSTOM")
        with self.assertRaises(ValueError):
            s.preset_schedules("CUSTOM", clock_times=["25:00"])
        rows = s.preset_schedules("CUSTOM", anchors=["lunch"], clock_times=["10:30"])
        self.assertEqual({r["kind"] for r in rows}, {"anchor", "clock"})

    def test_unknown_preset(self):
        with self.assertRaises(ValueError):
            s.preset_schedules("XYZ")


class ExpandTests(unittest.TestCase):
    def expand(self, meds, schedules):
        return s.expand_day(meds, schedules, ANCHORS, DAY)

    def test_bid_follows_anchors(self):
        slots = self.expand([med(1)], {1: s.preset_schedules("BID")})
        self.assertEqual([x.due_at.hour for x in slots], [7, 18])

    def test_before_meal_reminds_early(self):
        slots = self.expand([med(1, meal_rule="before", meal_offset_min=30)],
                            {1: s.preset_schedules("QD")})
        self.assertEqual(slots[0].due_at, datetime(2026, 12, 16, 7, 0))
        self.assertEqual(slots[0].remind_at, datetime(2026, 12, 16, 6, 30))

    def test_interval_fills_the_day(self):
        slots = self.expand([med(1)], {1: s.preset_schedules("Q8H", first_time="06:00")})
        self.assertEqual([x.slot_key for x in slots], ["06:00", "14:00", "22:00"])

    def test_date_range_inactive_and_prn_skipped(self):
        meds = [med(1, end_date="2026-12-15"), med(2, start_date="2026-12-17"),
                med(3, active=0), med(4, is_prn=1), med(5)]
        sch = {i: s.preset_schedules("QD") for i in range(1, 6)}
        self.assertEqual([x.medication_id for x in self.expand(meds, sch)], [5])

    def test_days_mask(self):
        mon_only = s.preset_schedules("QD", days_mask=0b1)
        self.assertEqual(self.expand([med(1)], {1: mon_only}), [])

    def test_missing_anchor_is_ignored(self):
        self.assertEqual(s.expand_day([med(1)], {1: s.preset_schedules("HS")},
                                      {"breakfast": "07:00"}, DAY), [])


class GroupTests(unittest.TestCase):
    def test_same_rule_within_window_join(self):
        meds = [med(1, meal_rule="after"), med(2, meal_rule="after"), med(3)]
        sch = {1: s.preset_schedules("QD"), 2: s.preset_schedules("QD"),
               3: s.preset_schedules("QD")}
        groups = s.group_slots(s.expand_day(meds, sch, ANCHORS, DAY))
        self.assertEqual(sorted(len(g) for g in groups), [1, 2])

    def test_far_apart_split(self):
        sch = {1: s.preset_schedules("CUSTOM", clock_times=["08:00"]),
               2: s.preset_schedules("CUSTOM", clock_times=["08:20"])}
        groups = s.group_slots(s.expand_day([med(1), med(2)], sch, ANCHORS, DAY))
        self.assertEqual(len(groups), 2)


class CutoffTests(unittest.TestCase):
    def test_half_interval(self):
        self.assertEqual(s.default_cutoff_min(s.preset_schedules("BID")), 360)
        self.assertEqual(s.default_cutoff_min(s.preset_schedules("Q6H")), 180)
        self.assertIsNone(s.default_cutoff_min([]))


if __name__ == "__main__":
    unittest.main()
