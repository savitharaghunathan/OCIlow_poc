# From one model edit to a verified KServe prediction

**Goal**   Complete one real run in **less than 600 seconds** on a CPU laptop, including the local registry round trip, trust checks, GitOps reconciliation and Kubernetes inference. Aim for 480 seconds to leave two minutes for variance. All times below are design budgets.

The [initiative README](https://github.com/cncf/toc/blob/689722f938bb1a0d29f80c69aadfec31dd39e695/tags/tag-developer-experience/initiatives/cloud-native-oci-compliant-inner-loop/README.md) puts Kubernetes at the finish line. The [annotation draft](https://github.com/cncf/toc/blob/689722f938bb1a0d29f80c69aadfec31dd39e695/tags/tag-developer-experience/initiatives/cloud-native-oci-compliant-inner-loop/annotations.md) makes the evidence behind the fields part of the test. [Issue #1740](https://github.com/cncf/toc/issues/1740) motivates a developer-facing agent experience.

## What the audience sees

An incident triage agent receives a synthetic checkout alert. A trained classifier selects one read-only tool, either a rollout history lookup or a latency lookup. The agent executes the selected tool against local fixtures and returns the observation. Its choice must come from the model. Keep the agent, fixtures and deployment configuration outside the model artifact.

1. Run the proposed command `model-cli demo --scenario triage` in a prepared starter project. It starts the clock and prompts for an edit to a labeled training example. Use the example of a latency spike immediately after a deployment. Display the changed row.
2. Save the change and let the command resume. Show training, evaluation, the published digest, evidence checks and the first local tool result.
3. Show the Git diff containing the same digest, Flux's observed commit and the new predictor pod's verification result. Call the KServe service through a port-forward. Print the prediction, the tool it triggered, the fixture observation and total elapsed time.
4. After the timed run, demonstrate the control case. Withhold the provenance attachment in a separate disposable repository. Show a failed verification and a predictor that never starts. Restore the complete graph and repeat successfully.

Use a tiny numeric logistic regression classifier trained on synthetic data with fixed seeds. Inputs include deployment age, error rate and latency change. Export to ONNX. Reserve two held-out probes that trigger different tools and a third probe sensitive to the edit. Establish expected results with real training before rehearsing. Reject a fixture that passes with a constant predictor. No cloud inference, GPU, large download or third-party model documentation is needed for this path.

This deliberately shows a small tool-using agent. It makes no claim about LLM performance. A separate GGUF exercise can test large-layer handling after the baseline works. It needs its own openness evidence.

## What counts toward ten minutes

The README explicitly excludes large model downloads and network-dependent setup. Use a declared **prepared laptop** for the headline result. Record setup time too, since a preinstalled cluster is an additional assumption.

- **Once, measured separately** — install pinned tools, start the container VM, create an isolated kind cluster, install KServe Standard mode and prerequisites, Flux and a private local Git remote. Start an empty local OCI registry. Configure trust roots, a test signing key and read-only cluster credentials. Cache generic builder, verifier and predictor images, plus dependencies. Prepare templates, documentation and synthetic inputs. Confirm the architecture of every image and both registry routes.
- **Before every timed run** — confirm there is no target model, signature, attestation, rendered deployment, running predictor or cached extracted model for the run. Use a unique repository path and service name. The Git source may exist with an empty deployment directory. Display the preflight report.
- **Inside the clock** — include the edit, model build, all evidence generation, packaging, signing, registry I/O, local execution, Git write, reconcile, pod startup, validation and a successful service request with its tool result. Count retries and human interaction. No pauses. Record the first local result as a split time.
- **Second benchmark** — repeat from a stopped cluster with cached dependencies, including provisioning. Publish this separately alongside a first-install measurement. State exactly which operations required the network. Never present a prepared result as a fresh install.

| Cumulative target | Budget | Required observation |
| --- | ---: | --- |
| 00:30 | 30 s | Start event, live edit and input hash |
| 01:15 | 45 s | Fresh ONNX weights, held-out evaluation and cards |
| 02:15 | 60 s | Annotation syntax checked, ModelPack built and final manifest pushed to staging |
| 03:15 | 60 s | Real signature, SPDX and provenance attached and discoverable |
| 04:15 | 60 s | Clean consumer verifies, unpacks and runs local probes |
| 05:00 | 45 s | Git commit recorded and Flux reconciles that revision |
| 07:00 | 120 s | New KServe pod independently verifies and becomes Ready |
| 08:00 | 60 s | Cluster predictions match, agent acts, evidence report saved |

## Replay as an application developer

The [developer discussion](https://github.com/cncf/toc/issues/1740#issuecomment-4229635410) also describes people integrating a curated model. Reuse the first run’s signed digest in a separate trial. Start from a clean workspace, change an agent test case and select the model by digest. Fetch and verify it, run the new case locally, then deploy to a fresh KServe service through Flux. Compare the selected tool and its output. Preserve the original signature and build provenance. Save the application evaluation separately.

Repeat in a [remote container workspace](https://github.com/cncf/toc/issues/1740#issuecomment-4207370946) with an isolated Kubernetes target and access to the same verified artifact. Record resource limits, bytes transferred, latency and verification outcomes. Report these consumption times separately because they omit model production.

## Proposed implementation

Extend [the existing model-cli prototype](https://github.com/lasomethingsomething/cli-prototype) if its current code permits a noninteractive local path. Start with a small Go driver of the same steps if it couples the wizard to external pushes or simulated checks. Do the first integration test with the underlying commands before building UI. Keep training and serving in pinned Python containers.

```text
edited inputs -> train / evaluate -> KitOps ModelPack -> staging registry @D
                                                            |
                                    Cosign + SPDX + in-toto evidence for D
                                                            |
                         clean local verify / unpack / infer @D
                                                            |
                         commit desired @D to isolated local Git
                                                            |
                         Flux -> KServe InferenceService -> new pod
                                                            |
                verify @D -> unpack into emptyDir -> read-only predictor
                                                            |
                         cluster response -> agent tool -> compare
```

**One artifact identity.** D is the digest of the final model manifest. Set annotations before signing. Capture the model file SHA-256 separately as W. Keep the serving image digest, policy version and input hash in the deployment record. Verify the actual loaded file against W at both consumers. A digest passed in an environment variable alone proves nothing about the loaded bytes.

**Two independent consumers.** A clean local container reads the verified model using the ONNX reference evaluator. The Kubernetes custom predictor uses ONNX Runtime. Select core ONNX operators compatible with both, disable ZipMap and check exporter output before locking it. If the operator set prevents that pairing, run ONNX Runtime locally too and require a different pack reader in the interoperability test. Report the narrower runtime coverage.

**GitOps boundary.** Generate a minimal KServe custom predictor manifest with a verification init container, shared emptyDir and read-only model mount in the predictor. Push only desired state to a dedicated local demo remote. Flux watches that path. Trigger a source refresh and reconciliation explicitly, wait for the exact revision and observed generation, then query the unique service. The init container fetches the model. Flux fetches the deployment configuration. Keep credentials and weights out of Git. Never push to the developer's current repository.

**Release boundary.** Use a private staging path to enable registry-based Cosign operations. No consumer gets a release reference until evidence verifies. For a policy requiring signing before any shared push, stage on loopback and copy the complete verified graph to the destination. Verify there again before GitOps. Never rebuild the model for the cluster.

## Build order and exit tests

Estimates assume one engineer and a working local container engine. Re-estimate after the first two experiments.

| Order | Work | Exit test | Estimate |
| --- | --- | --- | ---: |
| 1 | Inspect the current prototype's wizard, signer, deploy renderer and tests. Pin versions in a lock file. Prove kind, Flux, KServe and registry routing on arm64. | A local Git change creates a disposable custom predictor. An init probe can reach the registry and a port-forward returns a real prediction. | 1–2 days |
| 2 | Package one model with KitOps, inspect raw bytes with ORAS, attach evidence and try a second reader. | Original annotations survive. A fresh consumer can recover W by D. Missing evidence blocks startup. Record incompatible CLI versions and exact errors. | 1–2 days |
| 3 | Build the synthetic training fixture, two-tool agent, evaluation, cards, licenses and MOF configuration. | One edit changes W. Both tool branches run. A reviewer can trace every Class III component to the distribution. | 1–2 days |
| 4 | Implement the shared verifier and machine-readable results following the [verification profile](docs/research/PROFILE.md). | The same checks succeed on the laptop and in a fresh init container. All required negative tests fail closed. | 2 days |
| 5 | Compose the command, isolated Git handoff, Flux waits, KServe prediction and cleanup. | One invocation after the edit returns a matched prediction, action, revision and duration. No direct apply of the application. | 1–2 days |
| 6 | Measure, reproduce on another machine and publish the evidence package locally. | Three consecutive prepared runs under 600 s, negative demo, second registry report and setup-inclusive comparison. | 1–2 days |

Proposed commands are `doctor` (read-only), `setup` (dedicated resources), `demo`, `verify <repo>@sha256:…` and `clean --run <id>`. Only remove resources created for that run. Bound every wait by the remaining deadline. Preserve diagnostics on failure. Never silently fall back to a simulation.

## How to judge the result

- Start a monotonic timer before prompting for the edit. End after the service response and agent action pass assertions and the report is written. At 600 seconds mark a timeout. A Ready condition, cached response or local-only success cannot pass.
- Require the exact Git revision, new pod UID, successful init result, same D and W, same predicted classes and expected tool outputs. Compare probabilities with an initial absolute tolerance of 0.0001 on fixed probes. Record any change in tolerance with justification.
- Save `runs/<id>/report.json` with machine architecture, VM resources, tool versions, cache state, stage durations, retries, source revision, D, W, evidence digests, verification outcomes, pod identity, request IDs, outputs and final result. Keep the raw manifest, public verification records and sanitized logs. Redact tokens and keep private keys out of the report.
- Report every attempt, including failures, with median and maximum. One clean run demonstrates feasibility. Three consecutive passes on the named laptop are the proposed repeatability bar. Repeat on Linux amd64 before claiming portability.
- Deliver a short recording, replay instructions, observed compatibility table, example artifact graph and an issue-ready list of spec gaps. No public publishing or issue updates are part of this planning task.

## Follow-on work

After the timed path, compare admission policy enforcement with the init check. Record whether an invalid deployment was denied at admission, admitted but blocked at startup, or served. Add a CI replay with a separate verification identity, registry-to-registry promotion, rollback to a previously verified digest and Kubeflow Model Registry registration by immutable URI. Compare the init-container path with a supported image-volume mount and measure bytes copied, time and disk. Exercise an offline mirror and an enterprise trust policy. Keep these results separate from the first benchmark.
