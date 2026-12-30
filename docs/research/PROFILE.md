# What a verified model must prove

The [annotation conventions, draft v0.1](https://github.com/cncf/toc/blob/689722f938bb1a0d29f80c69aadfec31dd39e695/tags/tag-developer-experience/initiatives/cloud-native-oci-compliant-inner-loop/annotations.md) define nine mandatory fields and one recommended field for a single model. The draft revision, the profile version string and the model release version are three different values. The [example](../../examples/annotations.json) uses the draft's illustrative profile version `1.0.0` for testing. Confirm the intended value before publishing any claim of conformance.

## Manifest checklist

All keys below have the prefix `org.cncf.ai.` and belong on the **model manifest**. Fetch the actual manifest from the registry. An annotation on an index entry, descriptor or detached JSON file cannot substitute for a missing field there.

| Suffix | Level | Demo value | Consumer check |
| --- | --- | --- | --- |
| `interop.profile.version` | MUST | `1.0.0` | Parse SemVer, select a supported policy |
| `artifact.type` | MUST | `model` | One model per manifest |
| `lifecycle.status` | MUST | `experimental` | Distinguish maturity from conformance. Allow only in demo namespace |
| `model.mof.class` | MUST | `III` | Cross-check the release, components and evidence |
| `model.mof.version` | MUST | `1.0` | Load the matching MOF rules |
| `model.mof.components` | MUST | [Example CSV](../../examples/annotations.json) | Exact vocabulary, no surrounding spaces, required configuration and actual component coverage |
| `security.signing.framework` | MUST | `sigstore` | Verify a trusted signature for D |
| `security.sbom.format` | MUST | `spdx` | Parse the attached inventory and validate its link to D |
| `security.provenance.type` | MUST | `in-toto` | Verify the signed statement and subject D, then evaluate its contents |
| `packaging.format` | SHOULD | `modelpack` | Inspect ModelPack structure. ONNX is the weights format |

Reuse `org.opencontainers.image.{title,version,authors,source,created,licenses}` for identity. Record supported runtime, opset, CPU architecture, memory measured and accelerator needs in the model card and deployment record. The README discusses compatibility but the draft table does not assign mandatory runtime annotation names. Bring that gap to TAG review.

A future adapter gets its own manifest and links to its base via an OCI subject digest. No profile claim covers a composite bundle, prompt or agent. Lifecycle changes on the manifest produce a new digest and require new evidence. For this demo record deployment approval separately and leave the model experimental.

## Class III evidence procedure

Use [LF AI & Data MOF 1.0, sections 2–6](https://lfaidata.foundation/wp-content/uploads/sites/3/2025/01/05_White_paper_MOF_Specification.pdf). Build the distribution from the training run. The paths below are proposed logical paths within the unpacked artifact.

| Component | Evidence to ship and inspect |
| --- | --- |
| model-architecture | `docs/architecture.md` with feature order, preprocessing, classifier and output labels |
| final-model-parameters | `model/router.onnx`, with W recorded and final training state documented as applicable |
| technical-report or research-paper | `docs/report.md` with data generation, training, limitations and methods |
| evaluation-results | `eval/results.json`, raw outputs, benchmark version, metrics, custom benchmark inputs and definitions |
| model-card | `docs/model-card.md` with intended use, limits, runtime requirements and measured behavior |
| data-card | `docs/data-card.md` with synthetic data provenance, splits and limitations |
| model-openness-config-file | `mof.json`, including framework, release and component records, reviewed with the [Model Openness Tool](https://github.com/lfai/model_openness_tool) |

1. Include distribution and component license texts. Map each component to its actual path, SPDX license identifier and license path. Interpret MOF paths beginning with a slash relative to the distribution root. Never read arbitrary host paths. Keep the review decision and evidence for rights with the release.
2. Match the framework version and release identity. Map MOF integer class 3 to annotation `III`. Verify each listed component can be resolved after pull, including the configuration itself. Include additional vocabulary entries for any extra components provided, such as evaluation data. Sample model outputs are optional under MOF 1.0.
3. Compare the reviewed file set, component list and model card with the built artifact. An absent component, broken license link, unknown rights or mismatch prevents a Class III pass. Do not invent an `unknown` class. Keep incomplete artifacts outside the conformant path. Record human review separately from automated checks.
4. Repeat the checks against a fresh extraction from a second registry. A result applies only to the tested distribution and registry capabilities.

## Trust checks to implement

1. **Build and identify.** Use an existing ModelPack producer. Inspect the [manifest](https://github.com/modelpack/model-spec/blob/main/docs/spec.md) and [config](https://github.com/modelpack/model-spec/blob/main/docs/config.md), verify all descriptors, model filesystem metadata and weight layout. If the producer cannot add the draft keys, merge only manifest annotations before signing and republish via [ORAS](https://oras.land/docs/commands/oras_manifest_push/) in the same staging repository. Preserve existing fields and reject conflicting values. Record the resulting immutable digest D.
2. **Inventory.** Generate SPDX JSON with [Syft](https://github.com/anchore/syft). Ensure the model inventory actually includes file checksums, especially W, and identifies the model. Add a standards-based file inventory when package discovery alone is empty. Scan the predictor image separately. Attach the model SBOM as a signed attestation bound to D. Avoid embedding D inside a layer that contributes to D.
3. **Sign and attest.** Use [Cosign](https://docs.sigstore.dev/cosign/signing/signing_with_containers/) with a dedicated local key and independently provisioned public key. Sign D. Produce a separate signed [in-toto statement](https://github.com/in-toto/attestation/blob/main/spec/v1/statement.md) with subject D, source and input hashes, builder identity, build steps, tool versions, timestamps and W. Pin the accepted provenance predicate type and schema. Keep release approvals separate. Document the transparency log and offline verification policy of the pinned Cosign version. No implied SLSA level.
4. **Resolve and verify.** Discover evidence with [ORAS](https://oras.land/docs/commands/oras_discover/) and use Cosign's signature and [attestation verification](https://docs.sigstore.dev/cosign/verifying/attestation/) with the configured trust root. Require the right subject for each attachment and signed payload. Validate the predicate, issuer or public key, expected builder, inputs and evidence contents. Require all three results. Discovery alone proves availability only. Record whether the registry uses the OCI referrers API or a fallback.
5. **Serve.** Unpack only verified content into a fresh private directory, enforce safe paths and size bounds, check MOF files and compare W before exposing the read-only volume. The predictor reports the measured W and request ID. Return separate verdicts for metadata, signature, SBOM, provenance, MOF review, runtime compatibility and prediction.

## Required failure demonstrations

| Deliberate fault in an isolated test repository | Expected observation |
| --- | --- |
| Missing MUST field, bad enum, whitespace or missing MOF configuration token | Offline annotation check fails. Omitting only the SHOULD field warns |
| Valid fields with no real evidence | Offline shape passes. Full verification fails |
| Incomplete card, contradictory class or missing license text | Class III claim rejected |
| Signature from an untrusted key, missing SBOM, wrong-subject provenance or empty inventory | Block Git handoff and independently reject in the init container when exercising the fault there |
| Move a mutable tag after selection | Deployment still loads D or fails if D is unavailable |
| Change extracted weights, copy only the model across registries or drop a required referrer | Weight or evidence check fails before serving |
| Stale Ready pod, old Git revision, hard-coded tool or constant prediction | End-to-end assertion fails even if the service returns HTTP 200 |

Keep the signing framework field restricted to the two table values in the draft checker. Clarify how extensions will be namespaced, whether per-component licenses need additional annotations, and which runtime keys and profile version to emit before treating the draft as stable.
