# Research notes for the ten-minute demonstration

Research date 2026-12-29. These are documentation findings and proposed integration tests. No runtime combination has been certified here.

## What the initiative needs

The [issue and discussion](https://github.com/cncf/toc/issues/1740) set four outcomes. The [initiative README](https://github.com/cncf/toc/blob/689722f938bb1a0d29f80c69aadfec31dd39e695/tags/tag-developer-experience/initiatives/cloud-native-oci-compliant-inner-loop/README.md) and [annotation draft](https://github.com/cncf/toc/blob/689722f938bb1a0d29f80c69aadfec31dd39e695/tags/tag-developer-experience/initiatives/cloud-native-oci-compliant-inner-loop/annotations.md) narrow v1 to individual model artifacts. The GitHub CLI snapshot from 2026-12-29 at 19:52 EST contains both files in [the initiative directory at `689722f`](https://github.com/cncf/toc/tree/689722f938bb1a0d29f80c69aadfec31dd39e695/tags/tag-developer-experience/initiatives/cloud-native-oci-compliant-inner-loop). The issue was captured separately with 26 comments, most recently updated on December 14. The snapshot confirms the Kubernetes endpoint, the timing exclusions and the draft annotation table.

| Outcome | What to bring to TAG review |
| --- | --- |
| Developer experience | Screen recording and raw timings from a live edit through an agent action driven by a KServe prediction |
| Interoperability | Actual manifest plus a compatibility matrix across packers, registries, readers and runtimes |
| MOF Class III procedure | File-by-file evidence, component licenses, configuration, independent checks and deliberate failure examples |
| Verified delivery | Public verification material, signed digest, SBOM, provenance, Git revision, pod verification and a repeatable rejection test |

## What the issue discussion adds

| Discussion | Implication for this PoC |
| --- | --- |
| [March 13, registry and storage work](https://github.com/cncf/toc/issues/1740#issuecomment-4052127481) | Include Harbor and Kubernetes image volumes in the follow-up matrix. Measure compatibility with the actual ModelPack layers before relying on a mount. |
| [April 8, local and remote workspaces](https://github.com/cncf/toc/issues/1740#issuecomment-4207370946) and [April 11, AI developer role](https://github.com/cncf/toc/issues/1740#issuecomment-4229635410) | Demonstrate a developer consuming an existing model in addition to the engineer producing one. Replay the same digest in a remote container workspace and compare results. |
| [May 27, security tooling](https://github.com/cncf/toc/issues/1740#issuecomment-4557559114) | Use existing signature and attestation verifiers. Identify exactly which profile checks require new code. |
| [December 14, promotion and admission](https://github.com/cncf/toc/issues/1740#issuecomment-7684824552) | Reuse registry tests with [#2377](https://github.com/cncf/toc/issues/2377). Record admission decisions separately from init-container verification. An init failure occurs after the pod was admitted. |

These comments guide experiments. The v1 profile still covers a single model artifact.

## Start with the work already under way

[Model CLI](https://github.com/lasomethingsomething/cli-prototype) explicitly references #1740. Its published walkthrough describes a Go wizard, tool checks, a sample Iris model, local registry, minikube, Flux and a real KServe prediction. It describes simulated signing and verification, a clusterless walkthrough with simulated later phases and a setup estimate around ten minutes. The walkthrough also describes pushing to the current Git repository. These findings come from its README. Check the current implementation and open changes before claiming a gap still exists.

| Reuse candidate | First inspection | Proposed contribution if still missing |
| --- | --- | --- |
| Doctor, wizard and end-to-end harness | Trace the actual execution path from CLI flags to subprocesses. Find every simulation and skipped prediction. | Noninteractive mode with one deadline and explicit failure if a required check is skipped |
| Package and publish | Fetch the actual pushed manifest. Compare its annotations and layers with the generated local JSON. | Draft annotation adapter, real ModelPack mode, final digest capture and read-back test |
| Sign, audit and verify | Trace each success message to evidence for the deployed model. Check whether weights arrive via Git or OCI. | Real Cosign signature and attestations, shared verifier, tests for missing evidence |
| Flux, KServe and Iris | Use Iris to smoke-test the stack, record setup separately and inspect the pod's model source. | Dedicated demo Git remote, digest-only handoff, verified init container and one agent scenario |

Avoid a second wizard. Keep a small integration harness until the existing CLI can call it. Share test fixtures and verifiable failure reports upstream after review.

## Tool selection and risks

| Concern | Proposed choice and documentation | What must be demonstrated |
| --- | --- | --- |
| Workspace | [kind](https://kind.sigs.k8s.io/) on Docker for the first arm64 attempt, then rootless Podman. Retain minikube if the existing prototype already passes there. | Native images for every architecture, writable mounts, registry access from host and pod, and measured startup. Keep GPU optional |
| Packaging | [KitOps ModelPack mode](https://kitops.org/docs/integrations/modelpack/) with `kit pack . --use-model-pack`. [modctl](https://modelpack.org/implementations) provides a second implementation. | Inspect output against ModelPack. Check both directions and record unsupported operations. The [Kit CLI reference](https://kitops.org/docs/cli/cli-reference/) documents annotations on index entries. Test whether arbitrary manifest fields survive pack and push |
| Registry | [zot](https://github.com/project-zot/zot) locally, then a second isolated Distribution registry. Use [OCI Distribution](https://github.com/opencontainers/distribution-spec/blob/main/spec.md) and [ORAS discovery](https://oras.land/docs/commands/oras_discover/). | Test native referrers and fallback separately. Compare the entire subject graph and signed payloads after copy. A registry that keeps weights while losing evidence fails the promotion test |
| Trust | [Cosign signatures](https://docs.sigstore.dev/cosign/signing/signing_with_containers/), [attestations](https://docs.sigstore.dev/cosign/verifying/attestation/), [Syft](https://github.com/anchore/syft) and [MOF 1.0](https://lfaidata.foundation/wp-content/uploads/sites/3/2025/01/05_White_paper_MOF_Specification.pdf) | Require real checks in both places. Test local key mode without public uploads or external services. Compare Notation later. Do not infer MOF support from an OCI client's ability to display annotations |
| Inference | [scikit-learn export](https://onnx.ai/sklearn-onnx/auto_tutorial/plot_abegin_convert_pipeline.html), [ONNX reference evaluator](https://onnx.ai/onnx/api/reference.html) and [ONNX Runtime](https://onnxruntime.ai/docs/get-started/with-python.html) | Check numeric feature order, float precision, label mapping, export operators and identical decisions on held-out probes. Keep the predictor image independent of the weights |
| GitOps | [Flux GitRepository](https://fluxcd.io/flux/components/source/gitrepositories/) and [Kustomization](https://fluxcd.io/flux/components/kustomize/kustomizations/) against an isolated local Git server | Record commit and applied revision. A signed [Flux OCIRepository](https://fluxcd.io/flux/components/source/ocirepositories/) for deployment manifests is a possible future transport. Its verification would cover those manifests only |
| Deployment | [KServe Standard](https://kserve.github.io/website/docs/install/kserve-install) with a [custom predictor](https://kserve.github.io/website/docs/model-serving/predictive-inference/frameworks/custom-predictor). Test the [KitOps init image](https://kitops.org/docs/integrations/k8s-init-container/) with a fixed public key. | Confirm the chosen CRD preserves init containers and volumes in the rendered pod, test digest input and ModelPack extraction. Require an additional profile verifier for MOF, SBOM and provenance. If the stock image cannot process the artifact, run the same checked reader used locally in a pinned init image |
| Optimization | [KServe Modelcar documentation](https://kserve.github.io/website/docs/model-serving/storage/providers/oci) describes an image with a model directory and helper commands. | Do not assume a raw ModelPack can be run as a Modelcar. Test image volumes separately. Any repack creates a new artifact requiring its own verification and lineage |

**First integration risk**   A registry reachable on the laptop's loopback address may be unreachable from a pod. The [kind registry guide](https://kind.sigs.k8s.io/docs/user/local-registry) describes node runtime aliasing. An init container's own registry client also needs working DNS, TLS and credentials. Prove host push and unprivileged pod pull against the same digest and trusted registry identity before measuring the model path.

**Second integration risk**   A complete-looking model card can hide missing training or licensing evidence. A small owned synthetic fixture makes missing evidence observable. For a later weight-size experiment, [Qwen3 0.6B Q8_0](https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/blob/main/Qwen3-0.6B-Q8_0.gguf) is listed at about 639 MB. Pin its revision and checksum and test cold versus warm transfer separately. Its license tag alone cannot justify a Class III claim.

## Local environment observed

| Check | Observed in this session |
| --- | --- |
| Host | macOS arm64, Go 1.27.5, Python 3.9.6, Git, jq and uv available |
| Container clients | Docker 27.3.1 and Podman 6.2.1 present. Docker daemon unreachable here. The Podman machine query was blocked on its VM lock file. Recheck outside this sandbox |
| Kubernetes | kind 0.33.0 and kubectl 1.30.5 present. Select a compatible kubectl for the pinned control plane. No cluster readiness established |
| Missing on PATH | kit, modctl, oras, cosign, syft, flux, helm, minikube, zot and model-cli. Registry and orchestration components can run from pinned images |
| GitHub | gh 2.108.0 installed. API and DNS access failed in this session. The user's terminal reported an authenticated GitHub account |

No package installations, cluster creation, remote pushes or credential changes were performed. During setup capture the platform, actual tool versions, image digests, controller versions, VM memory, allocated CPUs, available disk and network dependencies. Check the pinned KServe release's dependencies and kubectl compatibility together.

## Compatibility experiments to record

| Test | Pass condition | Status |
| --- | --- | --- |
| KitOps → zot → modctl plus ORAS inspection | Same manifest and file hashes, expected annotation placement and evidence graph | Pending |
| modctl → registry → KitOps | Equivalent inputs survive a second producer and reader. Compare W across builds. Different manifests may have different D | Pending |
| Registry A → registry B | Preserve D, W, all required evidence and trusted verification under destination policy | Pending |
| Local → Flux → KServe | Same D and W, new revision, same predicted actions, measured time below threshold | Pending |
| Podman or Docker on a second architecture | Reproduce checks and document any unsupported image or networking mode | Pending |
| Offline mirror | Block external egress after setup and exercise the complete local trust chain with pinned roots | Pending |
| Local CLI support for MOF | Remove a component and test ORAS, KitOps and Podman AI Lab independently. Report display, resolution and actual policy enforcement separately | Pending |
