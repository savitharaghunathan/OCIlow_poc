import json
import unittest
from pathlib import Path

from check_annotations import PREFIX, check

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "annotations.json"


class AnnotationTests(unittest.TestCase):
    def setUp(self):
        self.fields = json.loads(EXAMPLE.read_text())

    def test_map_and_manifest(self):
        for doc in (self.fields, {"schemaVersion": 2, "annotations": self.fields}):
            self.assertEqual(check(doc), ([], []))

    def test_each_mandatory_field(self):
        keys = [k for k in self.fields if k.startswith(PREFIX) and
                k != PREFIX + "packaging.format"]
        self.assertEqual(len(keys), 9)
        for key in keys:
            with self.subTest(key=key):
                doc = self.fields.copy()
                del doc[key]
                self.assertTrue(check(doc)[0])

    def test_packaging_is_recommended(self):
        del self.fields[PREFIX + "packaging.format"]
        errors, warnings = check(self.fields)
        self.assertFalse(errors)
        self.assertTrue(warnings)

    def test_component_syntax_and_coverage(self):
        key = PREFIX + "model.mof.components"
        for token in (" model-card", "unknown", "model-card,", "model-metadata"):
            self.assertTrue(check({**self.fields, key: self.fields[key].replace(
                "model-card", token)})[0])
        self.fields[key] = self.fields[key].replace("technical-report", "research-paper")
        self.assertFalse(check(self.fields)[0])

    def test_reject_bad_values(self):
        for key, value in [
            ("artifact.type", "skill"), ("model.mof.class", "II"),
            ("lifecycle.status", "ready"), ("security.signing.framework", "fake"),
            ("security.sbom.format", "SPDX"), ("security.provenance.type", 1),
            ("interop.profile.version", "1.01.0"), ("interop.profile.version", "1.0"),
            ("interop.profile.version", "1.0.0-01"), ("packaging.format", "onnx"),
        ]:
            with self.subTest(key=key, value=value):
                self.assertTrue(check({**self.fields, PREFIX + key: value})[0])

    def test_bad_shapes(self):
        for doc in (None, [], {}, {"annotations": []}, {"schemaVersion": 2}):
            self.assertTrue(check(doc)[0])
