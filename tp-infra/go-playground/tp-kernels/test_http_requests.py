import json
import unittest

from http_requests import condense_vectors, parse_requests


class HttpRequestsTest(unittest.TestCase):
    def test_parses_several_requests_and_ignores_comments(self):
        requests = parse_requests('# exercice:1\nGET /a/_count\n\nPOST b/_search\n{"size": 1}')
        self.assertEqual([("GET", "/a/_count", ""), ("POST", "/b/_search", '{"size": 1}')],
                         [(request.method, request.path, request.body) for request in requests])

    def test_resolves_embed_with_quotes_and_parentheses(self):
        request = parse_requests('POST /a/_search\n{"v": "EMBED(l\'été (chaud) \\"ici\\")"}')[0]
        texts = []
        payload = request.payload(lambda text: texts.append(text) or [0.5])
        self.assertEqual((['l\'été (chaud) "ici"'], {"v": [0.5]}), (texts, json.loads(payload)))

    def test_rejects_invalid_json_and_missing_request_line(self):
        with self.assertRaises(ValueError):
            parse_requests('{"size": 1}')
        with self.assertRaises(ValueError):
            parse_requests("POST /a/_search\n{size: 1}")[0].payload(lambda text: [])

    def test_condenses_vectors(self):
        self.assertIn("(384 dims)", condense_vectors({"embedding": [0.1] * 384})["embedding"])


if __name__ == "__main__":
    unittest.main()
