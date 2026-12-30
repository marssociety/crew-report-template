import copy
import json
import pathlib
import unittest

from jsonschema import Draft7Validator

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


class Reports(unittest.TestCase):
    def setUp(self):
        self.schema = load("report_schema.json")
        self.summary = load("sample_final_mission_summary.json")

    def valid(self, report):
        return Draft7Validator(self.schema).is_valid(report)

    def test_the_schema_is_a_valid_schema(self):
        Draft7Validator.check_schema(self.schema)

    def test_the_examples_are_valid(self):
        for report in [load("sample_report.json"), load("crew_report_template_strict.json"), *load("reports.json"), self.summary]:
            self.assertTrue(self.valid(report), report["title"])

    def test_a_summary_with_only_text_is_valid(self):
        del self.summary["role_specific_data"]
        self.assertTrue(self.valid(self.summary))

    def test_the_earlier_end_of_mission_fields_are_still_valid(self):
        self.summary["role_specific_data"] = dict.fromkeys(
            ["mission_summary", "objectives_met", "science_summary", "operations_summary",
             "facility_condition", "recommendations", "lessons_learned", "crew_feedback"], "text")
        self.assertTrue(self.valid(self.summary))

    def test_mistakes_are_refused(self):
        def spoil(change):
            report = copy.deepcopy(self.summary)
            change(report["role_specific_data"])
            return report

        for change in (
            lambda d: d.update(projcts=[]),                              # a misspelled field
            lambda d: d["projects"][0].pop("title"),                     # a project with no title
            lambda d: d["evas"][0].pop("eva_number"),                    # an EVA with no number
            lambda d: d["evas"][0].update(total_time="three hours"),     # a time that is not h:mm
            lambda d: d["evas"][0].update(walking_distance_km="1.3"),    # a distance as text
        ):
            self.assertFalse(self.valid(spoil(change)))


if __name__ == "__main__":
    unittest.main()
