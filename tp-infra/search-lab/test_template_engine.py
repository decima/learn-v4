#!/usr/bin/env python3
"""Unit tests for template_engine.py."""

from __future__ import annotations

import unittest

from template_engine import TemplateError, extract_variables, render_template


class TemplateEngineTests(unittest.TestCase):
    def test_extract_variables(self) -> None:
        tpl = '{"q": "{{kw}}", "vec": {{kw|embed}}, "n": "{{limit|int}}"}'
        vars_info = extract_variables(tpl)
        self.assertEqual(
            vars_info,
            [
                {"name": "kw", "filters": ["embed", "str"]},
                {"name": "limit", "filters": ["int"]},
            ],
        )

    def test_render_with_embed_cache_and_types(self) -> None:
        calls: list[tuple[str, str]] = []

        def fake_embed(text: str, mode: str) -> list[float]:
            calls.append((text, mode))
            return [round(i * 0.01, 2) for i in range(20)]

        tpl = """
        {
          "size": "{{limit|int}}",
          "min_score": {{score|float}},
          "active": "{{flag|bool}}",
          "query": { "match": { "name": "{{kw}}" } },
          "knn": { "query_vector": "{{kw|embed}}" },
          "knn2": { "query_vector": {{kw|embed}} }
        }
        """
        compiled, preview, embed_count = render_template(
            tpl,
            {"limit": "5", "score": "0.75", "flag": "true", "kw": 'Pandemic "Legacy"'},
            fake_embed,
        )

        self.assertEqual(compiled["size"], 5)
        self.assertEqual(compiled["min_score"], 0.75)
        self.assertIs(compiled["active"], True)
        self.assertEqual(compiled["query"]["match"]["name"], 'Pandemic "Legacy"')
        self.assertEqual(len(compiled["knn"]["query_vector"]), 20)
        self.assertEqual(embed_count, 1)
        self.assertEqual(len(calls), 1)
        self.assertIn("20 dims", preview["knn"]["query_vector"])

    def test_missing_variable_fails_fast(self) -> None:
        with self.assertRaises(TemplateError):
            render_template('{"q": "{{missing}}"}', {}, lambda t, m: [])

    def test_invalid_filter_fails_fast(self) -> None:
        with self.assertRaises(TemplateError):
            render_template('{"q": "{{kw|nope}}"}', {"kw": "x"}, lambda t, m: [])


if __name__ == "__main__":
    unittest.main()
