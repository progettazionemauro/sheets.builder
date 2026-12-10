import unittest
from f60_revision_core import prepare_structural_revision


def state(names):
    return {'project': {'projectSlug': 'original', 'source': {'spreadsheetId': 's', 'sheetId': '2'}},
            'fields': [{'name': x, 'type': 'string', 'computed': False, 'locked': False}
                       for x in names], 'enums': {}, 'enumStyles': {}, 'constraints': {}}


class F60CoreTests(unittest.TestCase):
    def test_removed_added_and_preference_preserved(self):
        old = state(['id', 'a', 'gone'])
        old['fields'][1]['displayType'] = 'link'
        new = state(['id', 'a', 'new'])
        out, diff = prepare_structural_revision(old, new)
        self.assertEqual([x['name'] for x in out['fields']], ['id', 'a', 'new'])
        self.assertEqual(out['fields'][1]['displayType'], 'link')
        self.assertEqual(diff['removed_fields'], ['gone'])
        self.assertNotIn('displayType', new['fields'][1])

    def test_different_sheet_id_refused(self):
        old, fresh = state(['id']), state(['id', 'x'])
        fresh['project']['source']['sheetId'] = '3'
        with self.assertRaises(ValueError):
            prepare_structural_revision(old, fresh)

    def test_type_change_never_inherits_preferences(self):
        old, fresh = state(['id', 'a']), state(['id', 'a'])
        old['fields'][1]['displayType'] = 'geo'
        fresh['fields'][1]['type'] = 'int'
        out, _ = prepare_structural_revision(old, fresh)
        self.assertNotIn('displayType', out['fields'][1])

if __name__ == '__main__':
    unittest.main()
