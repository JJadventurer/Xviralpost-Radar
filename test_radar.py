import unittest
from radar import select, report

NOW = 1800000000
POST = dict(postId='123', handle='Example', snippet='AI 芯片与美股', lang='zh',
            createdAt=(NOW-1800)*1000, views=4000, replies=12)


class Tests(unittest.TestCase):
    def test_categories_and_duplicate(self):
        groups = select(dict(posts=[POST], day=[POST]), ['example'], NOW)
        for rows in groups.values():
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][:2], (True, 8000))

    def test_filter(self):
        for change in [dict(snippet='AI 总统'), dict(snippet='AI 返佣'), dict(handle='a/b'),
                       dict(createdAt=0), dict(snippet='@abc AI')]:
            self.assertFalse(any(select(dict(posts=[POST | change]), ['example'], NOW).values()))

    def test_empty_group(self):
        text = report(dict(posts=[POST], generated_at=NOW*1000), ['other'], NOW)
        self.assertIn('关注博主 · 0', text)
        self.assertIn('from%3Aother', text)

    def test_stale(self):
        with self.assertRaises(ValueError):
            report(dict(posts=[POST], generated_at=0), [], NOW)
