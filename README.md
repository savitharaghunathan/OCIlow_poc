# OCIlow PoC

This repository is a proposal for a developer workflow that takes a local model change to a verified Kubernetes prediction in under ten minutes. It is scoped to [CNCF TAG Developer Experience initiative #1740](https://github.com/cncf/toc/issues/1740).

The repository currently contains a build plan, a draft verification profile, an example annotation document, and an offline annotation checker. The complete workflow has not been implemented or timed; no end-to-end result or conformance claim is established here.

## Proposed demo

An engineer edits and trains a small model, packages it as a ModelPack, signs and publishes the artifact to an OCI registry, and commits the deployment configuration. Flux reconciles the change and KServe serves the model from a fresh pod. The laptop and pod both verify the artifact and report the same model digest. The target is a successful prediction and tool action in less than 600 seconds.

## Start here

| Path | Contents |
| --- | --- |
| [PLAN.md](PLAN.md) | Demo flow, timing budget, architecture, implementation tasks, and pass criteria |
| [docs/research/PROFILE.md](docs/research/PROFILE.md) | Proposed manifest fields, evidence checks, and failure cases |
| [docs/research/RECON.md](docs/research/RECON.md) | Research notes on the initiative, existing work, risks, and experiments |
| [examples/annotations.json](examples/annotations.json) | Example input for the draft annotation checker; it does not include supporting evidence |
| [scripts/check_annotations.py](scripts/check_annotations.py) | Offline syntax and required-field checker |
| [scripts/refresh-sources.sh](scripts/refresh-sources.sh) | Fetches current upstream initiative and issue snapshots |

## Check the example

Requires Python 3.9 or newer. From the repository root:

```sh
python3 scripts/check_annotations.py examples/annotations.json
```

The checker validates the shape of the draft fields and the proposed MOF component list. Passing does not verify signatures, evidence, legal rights, model quality, or MOF conformance.

## Refresh research sources

Run `./scripts/refresh-sources.sh` with network access and an authenticated GitHub CLI. It captures the current initiative files and issue discussion in a timestamped directory under `docs/research/upstream/`. Those downloaded snapshots are ignored by Git. Review changes against the [verification profile](docs/research/PROFILE.md); the script does not publish anything.

The checked-in research notes refer to the `cncf/toc` revision [`689722f`](https://github.com/cncf/toc/tree/689722f938bb1a0d29f80c69aadfec31dd39e695/tags/tag-developer-experience/initiatives/cloud-native-oci-compliant-inner-loop) and issue discussion reviewed on December 29, 2026.
