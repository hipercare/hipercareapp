import importlib.util
import unittest
from pathlib import Path


class PipelineDTOGeneratorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Only YAML loading needs the dev dependency. The milestone-record CI job
        # runs without it, so test the pure schema emitter with a local stub.
        import sys
        from types import ModuleType
        from unittest.mock import patch

        path = Path(__file__).resolve().parents[1] / "generate-pipeline-client.py"
        spec = importlib.util.spec_from_file_location("pipeline_dto_generator", path)
        module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {"yaml": ModuleType("yaml")}):
            spec.loader.exec_module(module)
        cls.module = module

    def test_unknown_types_and_remote_refs_deny(self):
        for value in [{}, {"type": "unrecognized"}, {"$ref": "https://example.invalid/schema"}]:
            with self.assertRaises(ValueError):
                self.module.schema_type(value)

    def test_objects_optionality_and_enum(self):
        result = self.module.schema_type(
            {
                "type": "object",
                "required": ["action"],
                "properties": {
                    "action": {"enum": ["accept", "reject"]},
                    "revision": {"type": "integer"},
                },
            }
        )
        self.assertIn('"action": "accept" | "reject";', result)
        self.assertIn('"revision"?: number;', result)

    def test_arrays_references_and_null(self):
        result = self.module.schema_type(
            {
                "type": "array",
                "items": {"oneOf": [{"$ref": "#/components/schemas/Draft"}, {"type": "null"}]},
            }
        )
        self.assertIn('components["schemas"]["Draft"]', result)
        self.assertIn("null", result)
        self.assertTrue(result.endswith("[]"))
