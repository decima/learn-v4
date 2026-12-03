import unittest
from unittest.mock import patch

from database_selection import NEO4J_USE, PSQL_CONNECT, DatabaseSelection, has_statement


@patch("database_selection.current_account", return_value="etu3")
class DatabaseSelectionTest(unittest.TestCase):
    def test_defaults_to_account(self, _account):
        self.assertEqual("etu3", DatabaseSelection(PSQL_CONNECT).target("SELECT 1").database)

    def test_command_keeps_line_numbers(self, _account):
        target = DatabaseSelection(PSQL_CONNECT).target("-- exercice:3\n\\c imdb\nSELECT 1")
        self.assertEqual(("imdb", "-- exercice:3\n\nSELECT 1", True), (target.database, target.query, target.has_command))

    def test_kept_database_applies_until_marker_overrides_one_cell(self, _account):
        selection = DatabaseSelection(NEO4J_USE)
        selection.keep(selection.target(":use lego").database)
        self.assertEqual("lego", selection.target("RETURN 1").database)
        self.assertEqual("neo4j", selection.target("// exercice:1 base:neo4j\nRETURN 1").database)
        self.assertEqual("lego", selection.target("RETURN 1").database)

    def test_command_is_only_read_first(self, _account):
        self.assertFalse(DatabaseSelection(PSQL_CONNECT).target("SELECT 1;\n\\c imdb").has_command)

    def test_detects_statements(self, _account):
        self.assertEqual((False, True), (has_statement("// rien\n\n"), has_statement("// a\nRETURN 1")))


if __name__ == "__main__":
    unittest.main()
