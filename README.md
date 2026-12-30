# OCIlow PoC

OCIlow is a proof of concept for taking a local model change through artifact verification and into a Kubernetes prediction in under ten minutes. It is scoped to [CNCF TAG Developer Experience initiative #1740](https://github.com/cncf/toc/issues/1740).

**Current state:** this repository has a plan, a proposed verification profile, an example annotation document, and a working offline checker for the proposed annotation shape. The build, signing, registry, GitOps, and Kubernetes steps are not implemented here, and the ten-minute target has not been measured. Passing the checker is not a conformance result.

## Proposed demo

An engineer edits and trains a small model, packages it as a ModelPack, signs and publishes the artifact to an OCI registry, and commits the deployment configuration. Flux reconciles the change and KServe serves the model from a fresh pod. The laptop and pod both verify the artifact and report the same model digest. The target is a successful prediction and tool action in less than 600 seconds.

## Run what exists

Requires Python 3.9 or newer. From the repository root, check the included example:

```sh
python3 scripts/check_annotations.py examples/annotations.json
```

Expected result:

```text
Annotation shape passed. Evidence and MOF compliance remain unverified.
```

The checker exits nonzero and prints errors for missing or malformed fields. It accepts either a direct annotation map, like the example, or an object with an `annotations` map. It does not inspect an OCI artifact or validate signatures, SBOMs, provenance, file contents, licenses, or model behavior.

## Project files

| Path | Contents |
| --- | --- |
| [PLAN.md](PLAN.md) | Proposed demo flow, timing budget, architecture, implementation tasks, and pass criteria |
| [docs/research/PROFILE.md](docs/research/PROFILE.md) | Proposed manifest fields, evidence checks, and failure cases |
| [docs/research/RECON.md](docs/research/RECON.md) | Research notes on the initiative, existing work, risks, and experiments |
| [examples/annotations.json](examples/annotations.json) | Example input for the draft annotation checker; it does not include supporting evidence |
| [scripts/check_annotations.py](scripts/check_annotations.py) | Offline annotation shape checker |
| [scripts/test_annotations.py](scripts/test_annotations.py) | Unit tests for checker behavior |
| [scripts/refresh-sources.sh](scripts/refresh-sources.sh) | Fetches current upstream initiative and issue snapshots |

## Next implementation step

Follow the build order in [PLAN.md](PLAN.md): first inspect the referenced `model-cli` prototype and prove that a local registry, kind, Flux, and KServe can complete a real prediction on the target machine. Then test ModelPack packaging and evidence verification against the same immutable digest. Record actual versions and results before claiming compatibility or timing.

## Refresh research sources

Run `./scripts/refresh-sources.sh` with network access and an authenticated GitHub CLI. It captures the current initiative files and issue discussion in a timestamped directory under `docs/research/upstream/`. Those downloaded snapshots are ignored by Git. Review changes against the [verification profile](docs/research/PROFILE.md); the script does not publish anything.

The checked-in research notes refer to the `cncf/toc` revision [`689722f`](https://github.com/cncf/toc/tree/689722f938bb1a0d29f80c69aadfec31dd39e695/tags/tag-developer-experience/initiatives/cloud-native-oci-compliant-inner-loop) and issue discussion reviewed on December 29, 2026.
