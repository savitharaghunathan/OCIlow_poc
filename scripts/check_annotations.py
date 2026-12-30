"""Offline structural check for the proposed v1 / MOF 1.0 Class III demo."""
import argparse
import json
import re
import sys
from pathlib import Path

PREFIX = "org.cncf.ai."
ENUMS = {
    "artifact.type": {"model"},
    "lifecycle.status": {"experimental", "validated", "deprecated", "product-ready"},
    "model.mof.class": {"I", "II", "III"},
    "security.signing.framework": {"sigstore", "notation"},
    "security.sbom.format": {"spdx", "cyclonedx"},
    "security.provenance.type": {"slsa-v1.0", "in-toto"},
}
COMPONENTS = set("""
datasets data-preprocessing-code model-architecture final-model-parameters
intermediate-model-parameters model-metadata training-code inference-code
evaluation-code evaluation-data evaluation-results supporting-libraries-and-tools
model-card data-card technical-report research-paper sample-model-outputs
model-openness-config-file
""".split())
REQUIRED = {
    "model-architecture", "final-model-parameters", "evaluation-results",
    "model-card", "data-card", "model-openness-config-file",
}
NUMBER = r"(?:0|[1-9][0-9]*)"
PRE = rf"(?:{NUMBER}|[0-9]*[a-zA-Z-][a-zA-Z0-9-]*)"
VERSION = re.compile(
    rf"1\.{NUMBER}\.{NUMBER}(?:-{PRE}(?:\.{PRE})*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
)


def check(document):
    if not isinstance(document, dict):
        return ["expected a JSON object"], []
    fields = document.get("annotations", document)
    if not isinstance(fields, dict):
        return ["expected an annotation map"], []
    errors, warnings = [], []
    if not all(isinstance(v, str) for v in fields.values()):
        return ["annotation values must be strings"], []
    for suffix, allowed in ENUMS.items():
        key = PREFIX + suffix
        if fields.get(key) not in allowed:
            errors.append(f"{key} must be one of {sorted(allowed)}")
    if not VERSION.fullmatch(fields.get(PREFIX + "interop.profile.version", "")):
        errors.append("interop.profile.version must be a v1 SemVer for this demo")
    if fields.get(PREFIX + "model.mof.version") != "1.0":
        errors.append("this demo requires model.mof.version 1.0")
    if fields.get(PREFIX + "model.mof.class") in {"I", "II"}:
        errors.append("valid class outside this demo's Class III checker")
    tokens = set(fields.get(PREFIX + "model.mof.components", "").split(","))
    for token in sorted(tokens - COMPONENTS):
        errors.append(f"unknown or malformed MOF component {token!r}")
    for token in sorted(REQUIRED - tokens):
        errors.append(f"missing MOF component {token}")
    if not tokens.intersection({"technical-report", "research-paper"}):
        errors.append("expected a technical-report or research-paper")
    packaging = PREFIX + "packaging.format"
    if packaging not in fields:
        warnings.append(f"{packaging} is recommended")
    elif fields[packaging] != "modelpack":
        errors.append("packaging.format must be modelpack when present in this demo")
    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        errors, warnings = check(json.loads(args.file.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    for message in warnings:
        print("WARNING", message, file=sys.stderr)
    for message in errors:
        print("ERROR", message, file=sys.stderr)
    if errors:
        return 1
    print("Annotation shape passed. Evidence and MOF compliance remain unverified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
