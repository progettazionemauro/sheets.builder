import copy
import unittest
from schema_revision_f60 import compare_schema_revisions, InvalidSchemaRevision


def state(names, enums=None):
    return {
        "fields": [{"name": name, "type": "string", "computed": False, "locked": False}
                   for name in names],
        "enums": enums or {},
    }


class RevisionComparisonTests(unittest.TestCase):
    def test_append_is_compatible(self):
        result = compare_schema_revisions(state(["id", "a"]), state(["id", "a", "b"]))
        self.assertTrue(result["compatible_additive"])
        self.assertEqual(result["added_fields"], ["b"])

    def test_insertion_requires_approval(self):
        result = compare_schema_revisions(state(["id", "a"]), state(["id", "b", "a"]))
        self.assertFalse(result["compatible_additive"])
        self.assertTrue(result["requires_explicit_approval"])

    def test_removal_requires_approval(self):
        result = compare_schema_revisions(state(["id", "a"]), state(["id"]))
        self.assertEqual(result["removed_fields"], ["a"])
        self.assertFalse(result["compatible_additive"])

    def test_reorder_is_reported(self):
        result = compare_schema_revisions(state(["id", "a", "b"]), state(["id", "b", "a"]))
        self.assertTrue(result["reordered_fields"])
        self.assertFalse(result["compatible_additive"])

    def test_enum_append_is_compatible(self):
        result = compare_schema_revisions(state(["id"], {"anno": ["2024"]}),
                                          state(["id"], {"anno": ["2024", "2025"]}))
        self.assertTrue(result["compatible_additive"])

    def test_enum_removal_requires_approval(self):
        result = compare_schema_revisions(state(["id"], {"anno": ["2024", "2025"]}),
                                          state(["id"], {"anno": ["2025"]}))
        self.assertFalse(result["compatible_additive"])

    def test_type_change_requires_approval(self):
        old, new = state(["id"]), state(["id"])
        new["fields"][0]["type"] = "int"
        result = compare_schema_revisions(old, new)
        self.assertIn("id", result["changed_technical_fields"])
        self.assertFalse(result["compatible_additive"])

    def test_inputs_unchanged(self):
        old, new = state(["id", "a"]), state(["id", "b"])
        saved = copy.deepcopy((old, new))
        compare_schema_revisions(old, new)
        self.assertEqual((old, new), saved)

    def test_duplicate_fields_rejected(self):
        with self.assertRaises(InvalidSchemaRevision):
            compare_schema_revisions(state(["id"]), state(["id", "id"]))

    def test_change_in_visible_preference_not_structural(self):
        old, new = state(["id"]), state(["id"])
        old["fields"][0]["visibleInViewer"] = True
        new["fields"][0]["visibleInViewer"] = False
        self.assertTrue(compare_schema_revisions(old, new)["compatible_additive"])


if __name__ == "__main__":
    unittest.main()
