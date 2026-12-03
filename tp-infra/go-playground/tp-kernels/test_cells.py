import unittest

from cells import Cell, SharedDeclarations


class CellsTest(unittest.TestCase):
    def test_splits_declarations_and_body(self):
        cell = Cell.parse("const a = 1;\n// exercice:4\nconsole.log(a);")
        self.assertEqual(("ex4", "const a = 1;\n"), (cell.name, cell.declarations))

    def test_rejects_missing_or_unsafe_marker(self):
        for code in ("console.log(1)", "// exercice:../../x\nconsole.log(1)"):
            with self.assertRaises(ValueError):
                Cell.parse(code)

    def test_keeps_complete_module_untouched(self):
        code = "module.exports = async () => {};"
        rendered = SharedDeclarations().render("a", Cell.parse(code), "redisClient")
        self.assertEqual(code, rendered.source)

    def test_preserves_cell_line_numbers(self):
        shared = SharedDeclarations()
        shared.remember("a", Cell.parse("const a = 1;\n\n// exercice:1\n"))
        rendered = shared.render("b", Cell.parse("const b = 2;\n// exercice:2\nTARGET"), "redisClient")
        self.assertEqual("TARGET", rendered.source.splitlines()[rendered.line_offset + 2])

    def test_rerun_only_sees_previous_cells(self):
        shared = SharedDeclarations()
        for cell_id in ("a", "b", "c"):
            shared.remember(cell_id, Cell.parse(f"const {cell_id} = 1;\n// exercice:1\n"))
        self.assertEqual(["const a = 1;\n"], shared.before("b"))


if __name__ == "__main__":
    unittest.main()
