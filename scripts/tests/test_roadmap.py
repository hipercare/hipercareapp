"""Check small-PR traceability and labels without granting any milestone acceptance."""

import json
import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEAF = re.compile(r"M\d{2}-T\d{2}\.\d{2}")
PARENT = re.compile(r"M\d{2}-T\d{2}")
GATES = {"ENV", "NET", "PG", "BROWSER", "ID", "CLIN", "OPS", "MODEL", "RELEASE", "SELECT"}


def roadmap_rows(text):
    rows = []
    for line in text.splitlines():
        if line.startswith("|"):
            fields = [field.strip() for field in line.strip().strip("|").split("|")]
            # Include malformed leaf-like IDs so they fail validation instead of
            # silently disappearing from the issue inventory.
            if re.match(r"M\d{2}-T\d{2}\.", fields[0]):
                rows.append(fields)
    return rows


def dependency_errors(rows):
    """Return errors, including cycles, rather than hanging on a malformed graph."""
    graph = {row[0]: [] if row[6] == "-" else row[6].split(",") for row in rows}
    errors, visiting, visited = [], set(), set()

    def visit(node):
        if node not in graph:
            errors.append(f"Unknown dependency {node}")
            return
        if node in visiting:
            errors.append(f"Dependency cycle through {node}")
            return
        if node in visited:
            return
        visiting.add(node)
        for dependency in graph[node]:
            visit(dependency)
        visiting.remove(node)
        visited.add(node)

    for node in graph:
        visit(node)
    return errors


class RoadmapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (ROOT / "ROADMAP.md").read_text()
        cls.rows = roadmap_rows(cls.text)
        cls.labels = {
            label["name"]
            for label in json.loads((ROOT / "scripts/github-labels.json").read_text())["labels"]
        }
        cls.parents = {
            parent: status
            for status, parent in re.findall(
                r"^- \[[ x]\] `\[([^]]+)\]` \*\*(M\d{2}-T\d{2})\*\*",
                (ROOT / "PLAN.md").read_text(),
                re.MULTILINE,
            )
        }

    def test_leaf_shape_size_unique_ids_and_known_parents(self):
        self.assertTrue(self.rows)
        ids = [row[0] for row in self.rows]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate leaf IDs")
        for row in self.rows:
            with self.subTest(leaf=row[0]):
                self.assertEqual(len(row), 8)
                self.assertTrue(all(row))
                self.assertIsNotNone(LEAF.fullmatch(row[0]))
                self.assertIn(row[0].split(".")[0], self.parents)
                self.assertIn(row[3], {"1", "2", "3", "4"})
                self.assertGreater(len(row[1]), 12)
                self.assertGreater(len(row[2]), 40)
                self.assertTrue(row[7] == "-" or set(row[7].split("+")) <= GATES)

    def test_all_parents_are_decomposed_or_explicitly_historical(self):
        historical_text = self.text.split("| Historical parent tasks", 1)[1].split("### Gates", 1)[
            0
        ]
        historical = set(PARENT.findall(historical_text))
        done = {parent for parent, status in self.parents.items() if status == "DONE"}
        self.assertEqual(historical, done)
        decomposed = {row[0].split(".")[0] for row in self.rows}
        self.assertEqual(decomposed | historical, set(self.parents))

    def test_every_leaf_label_is_in_the_catalog(self):
        for row in self.rows:
            with self.subTest(leaf=row[0]):
                self.assertIn(f"milestone:{row[0][:3].lower()}", self.labels)
                self.assertIn(f"size:{row[3]}h", self.labels)
                self.assertIn(f"type:{row[5]}", self.labels)
                for component in row[4].split(","):
                    self.assertIn(f"component:{component}", self.labels)

    def test_catalog_covers_every_inventoried_component_without_collisions(self):
        components = tomllib.loads((ROOT / "publication/components.toml").read_text())["components"]
        expected = set()
        for component in components:
            name = component["name"]
            slug = (
                "ehrfire-client-browser"
                if name == "@ehrfire/client"
                else name.removeprefix("@").replace("/", "-")
            )
            expected.add(f"component:{slug}")
            self.assertIn(f"| {slug} ", self.text)
        self.assertEqual(len(expected), len(components))
        self.assertEqual(expected, {name for name in self.labels if name.startswith("component:")})

    def test_dependencies_exist_and_are_acyclic(self):
        self.assertEqual(dependency_errors(self.rows), [])

    def test_dependency_checker_rejects_missing_and_cyclic_references(self):
        self.assertTrue(dependency_errors([["A", "", "", "", "", "", "missing"]]))
        self.assertTrue(
            dependency_errors([["A", "", "", "", "", "", "B"], ["B", "", "", "", "", "", "A"]])
        )

    def test_parser_does_not_silently_drop_malformed_leaf_ids(self):
        rows = roadmap_rows("| M01-T01.bad | title | check | 4 | scripts | test | - | - |")
        self.assertEqual(len(rows), 1)
        self.assertIsNone(LEAF.fullmatch(rows[0][0]))

    def test_all_original_vertical_slice_checkpoints_are_present(self):
        ids = set(re.findall(r"^\| VS-(\d{2})\s*\|", self.text, re.MULTILINE))
        self.assertEqual(ids, {f"{number:02}" for number in range(1, 24)})


if __name__ == "__main__":
    unittest.main()
