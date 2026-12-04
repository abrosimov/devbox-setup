# Client Cryptographic Hardening & Post-Quantum Migration

## 1. Context

This task is the first phase of an incremental cryptographic security improvement of my personal infrastructure.

The current phase concerns local macOS client machines and the `devbox-setup` repository.

There is no known security incident, credential compromise, or active targeted attack. This is preventive hardening, not incident response.

There is no requirement to complete the entire post-quantum migration immediately.

Correctness, security, reliability, compatibility, recoverability, and maintainability take precedence over migration speed.

My environment includes:

- Multiple Apple Silicon Macs.
- Homebrew-managed developer tooling.
- Existing SSH identities and SSH configuration.
- Existing Git and GitHub workflows.
- macOS Keychain.
- Potentially multiple SSH agent implementations.
- AI coding agents and containerized development environments.
- Two YubiKey 5C NFC hardware security keys with firmware 5.4.3.
- Remote infrastructure managed separately through `setup_lab`.
- Caddy, OpenBao, Bitwarden, and other remote services that will be addressed in subsequent phases.

Do not assume that the current machine matches any previously known configuration. Discover its actual state.

Do not assume that all Macs have the same operating system version, installed software, configuration, or ownership model.

Corporate-managed machines must be treated separately. Do not bypass MDM or organizational security policies.

## 2. Objectives

Establish a reliable, reproducible, maintainable client-side cryptographic security baseline supporting modern classical and hybrid post-quantum cryptography.

The immediate objectives are:

1. Audit existing client-side cryptographic tooling and configuration.
2. Identify weaknesses, obsolete algorithms, configuration inconsistencies, and compatibility risks.
3. Research currently available stable cryptographic improvements.
4. Produce an evidence-based security assessment.
5. Produce a persistent, independently executable implementation plan.
6. Prepare the local machine for hybrid post-quantum SSH authentication.
7. Generate new independent hybrid post-quantum SSH identities without replacing existing identities.
8. Integrate approved reproducible changes into `devbox-setup`.
9. Independently review the implementation before applying it.
10. Apply the approved configuration to the local machine.
11. Verify the resulting state and preservation of existing workflows.

Prefer upstream-supported, standardized, mature implementations over experimental solutions and custom cryptographic constructions.

The desired outcome is a prepared client machine, not a completed infrastructure-wide cryptographic migration.

## 3. Threat model

Consider at least the following threat classes:

- Future compromise of classical asymmetric cryptography.
- Harvest Now, Decrypt Later attacks.
- Weak or obsolete cryptographic algorithms.
- Insecure cryptographic configuration.
- Downgrade and insecure fallback behavior.
- Credential theft.
- Unauthorized use of SSH agent identities.
- Exposure of credentials to AI agents and containers.
- Supply-chain compromise.
- Accidental credential replacement or deletion.
- Loss of access caused by incompatible configuration changes.
- Inconsistent configuration across multiple client machines.
- Unsafe credential lifecycle automation.

Distinguish mathematical cryptographic threats from implementation vulnerabilities and operational security failures.

Do not treat unverified claims about AI-assisted cryptographic breakthroughs as established facts.

Do not assume that post-quantum cryptography protects against compromised endpoints, malicious local processes, stolen credentials, or unauthorized use of an unlocked SSH agent.

Prioritize mitigations based on practical security benefit, not theoretical algorithm strength alone.

## 4. Scope

### 4.1. In scope

- Local macOS client-side cryptographic tooling.
- OpenSSH client binaries and related utilities.
- SSH client cryptographic algorithms.
- SSH client configuration.
- SSH identity generation and management.
- SSH agent integration.
- macOS Keychain integration assessment.
- Homebrew-managed cryptographic tooling.
- OpenSSL and relevant TLS implementations.
- Git SSH integration assessment.
- Local TLS client capabilities.
- Relevant read-only assessment of other cryptographic tooling.
- Repository-managed provisioning.
- Documentation and verification of approved changes.

### 4.2. Explicitly out of scope

- Remote server configuration.
- Server-side SSH hardening.
- Changes to remote `authorized_keys`.
- Deployment or registration of newly generated public keys.
- Changes to GitHub account security settings.
- Changes to Caddy, Cloudflare, Let's Encrypt, OpenBao, Bitwarden, or WireGuard.
- Changes to `setup_lab`.
- Revocation, replacement, rotation, or retirement of existing credentials.
- YubiKey application configuration.
- YubiKey PIN, PUK, management key, slot, or credential changes.
- YubiKey firmware changes.
- Recovery architecture redesign.
- Backup encryption migration.
- Changes to macOS SIP, Secure Boot, FileVault, or MDM configuration.
- Enabling or reconfiguring the local SSH server.
- General-purpose operating system hardening unrelated to the cryptographic objectives.
- Unrelated repository refactoring.

Do not expand the implementation scope when discovering additional problems.

Record out-of-scope findings separately, including their potential impact and suggested future remediation.

A newly discovered problem is not authorization to fix it.

## 5. Mandatory safety constraints

These constraints apply to every execution phase.

### 5.1. Credential preservation

- Never overwrite, delete, revoke, rotate, or replace an existing private key.
- Never remove an existing public key.
- Never modify remote credentials or remote infrastructure.
- Never modify existing `authorized_keys`.
- Never remove or replace existing `known_hosts` entries.
- Never automatically accept an unknown or changed host key.
- Never disable host key verification.
- Never silently fall back to a weaker identity type.
- Never generate an unencrypted personal SSH private key.
- Never automatically synchronize private keys between machines.

### 5.2. Secret handling

- Never read, print, inspect, upload, or transmit private key contents into agent context.
- Never expose passwords, recovery material, authentication tokens, or other secrets.
- Never pass secrets through command arguments, environment variables, shell history, logs, or repository files.
- Never automatically access Keychain secrets.
- Never dump complete environment variables or unrestricted configuration files.
- Never enumerate unrelated personal files.
- Never access browser credentials, password managers, recovery archives, or unrelated encrypted data.
- Never send local configuration or credential metadata to external research services.
- Sanitize all command output before including it in reports.
- Do not include unnecessary personally identifiable information, internal hostnames, usernames, IP addresses, or credential fingerprints in version-controlled documentation.

Public key fingerprints are not private keys, but they may still be identifying infrastructure metadata. Keep machine-specific audit information local unless explicitly approved for publication.

Use trusted cryptographic utilities to perform cryptographic operations without exposing secret material to the agent.

### 5.3. Operating system and package management

- Never replace binaries under `/usr/bin` or other macOS-managed system locations.
- Never modify the system trust store.
- Never disable SIP, Secure Boot, Gatekeeper, FileVault, or MDM controls.
- Never perform a global `brew upgrade`.
- Never install arbitrary packages discovered during research without approval.
- Never execute untrusted installation scripts.
- Never introduce an experimental cryptographic fork solely to obtain stronger nominal parameters.
- Never implement custom cryptographic primitives.
- Never disable security warnings merely to reduce noise.
- Never weaken an existing security control.
- Never perform destructive or irreversible actions.

### 5.4. Repository safety

- Respect existing repository architecture and conventions.
- Read applicable `AGENTS.md` files.
- Preserve unrelated working tree changes.
- Never reset, clean, stash, or overwrite unrelated user changes.
- Never introduce a new configuration management framework for this task.
- Never commit, push, publish, or open a pull request without explicit authorization.

### 5.5. Authorization

Do not request elevated privileges during the audit.

If an approved implementation requires elevated privileges, explain:

- The exact command.
- Why it is required.
- Its expected effect.
- Its security implications.
- Its rollback procedure.

Obtain explicit authorization before executing it.

Sandbox approval is not equivalent to approval of the implementation plan.

An approved implementation plan is not authorization for arbitrary commands outside its scope.

If any requirement conflicts with a safety constraint, stop the affected operation and report the conflict.

## 6. Execution model

Execute the task in five distinct phases.

Each phase must be independently executable in a fresh Codex session.

No phase may depend on access to the previous session's conversation or hidden reasoning.

Persistent artifacts are the primary mechanism for transferring context between phases.

Do not automatically proceed to the next phase.

### Phase A — Audit and Planning

Perform read-only inspection and research.

Produce a persistent audit and implementation plan.

Creating or updating the planning artifact is the only permitted repository modification during this phase.

Do not install packages, modify system configuration, generate credentials, or update dependencies.

Stop after producing the planning artifact.

Wait for explicit user approval.

### Phase B — Repository Implementation

Read the original task specification and the approved implementation plan.

Verify that the approved plan's assumptions still hold.

Implement only approved repository changes.

Implement provisioning logic, configuration, documentation, and tests.

Do not apply the provisioning to the actual workstation.

Do not install or upgrade local packages.

Do not generate production SSH identities.

Isolated tests using temporary directories and disposable, non-production credentials are permitted if they are part of the approved plan.

Stop after producing the implementation results artifact.

### Phase C — Independent Security Review

Perform an independent review in a fresh session.

Review the original requirements, approved plan, implementation diff, and test results.

Do not rely on the implementation agent's reasoning or conclusions as evidence.

Do not modify the implementation or the approved plan.

Produce a separate review artifact.

If blocking findings exist, stop and require remediation and another review.

Do not apply the implementation.

### Phase D — Local Apply and Verification

Proceed only after explicit user approval of the reviewed implementation.

Apply the approved changes to the current macOS machine.

Verify installed capabilities before changing effective configuration.

Generate the new machine-specific hybrid post-quantum SSH identity through a trusted interactive terminal.

Preserve all existing credentials and trust relationships.

Perform the approved local verification procedures.

Update the implementation results artifact with actual application results.

Stop after application and verification.

### Phase E — Final Independent Verification

Perform a read-only verification in a fresh session.

Verify the actual local machine state against:

- Original requirements.
- Approved plan.
- Reviewed implementation.
- Application results.
- Acceptance criteria.
- Security invariants.

Do not modify system configuration, credentials, or repository implementation.

Produce a final verification artifact.

Report unresolved findings and future migration requirements.

## 7. Persistent artifacts

Follow existing repository documentation conventions where appropriate.

If no suitable convention exists, use the following directory and filenames:

- `docs/security/client-cryptographic-hardening/requirements.md`
- `docs/security/client-cryptographic-hardening/plan.md`
- `docs/security/client-cryptographic-hardening/results.md`
- `docs/security/client-cryptographic-hardening/review.md`
- `docs/security/client-cryptographic-hardening/verification.md`

The original task specification must remain available to every subsequent phase.

Treat the approved plan as the authoritative implementation contract.

The implementation agent must never silently modify the approved plan to justify deviations.

Material changes require explicit user approval and an updated plan before implementation continues.

Maintain traceability between:

- Requirements.
- Findings.
- Decisions.
- Implementation steps.
- Modified files.
- Acceptance criteria.
- Verification results.

Do not create an additional workflow engine, orchestration framework, or general-purpose artifact management system for this task.

Plain Markdown artifacts are sufficient.

Keep sensitive machine-specific audit evidence in an appropriately protected local location outside version control.

## 8. Research requirements

Research cryptographic capabilities as of the actual execution date.

Prioritize authoritative sources:

- OpenSSH upstream documentation and release notes.
- OpenBSD manual pages.
- NIST cryptographic standards.
- Published RFCs.
- Relevant IETF specifications.
- Apple Platform Security documentation.
- Official Homebrew formula documentation.
- OpenSSL documentation and release notes.
- Official documentation and security advisories for installed software.

Use publicly available documentation without including sensitive local information in research queries.

Distinguish between:

- Standardized algorithms.
- Draft specifications.
- Stable upstream implementations.
- Experimental implementations.
- Vendor-specific extensions.
- Algorithms supported by installed binaries.
- Algorithms enabled by default.
- Algorithms enabled by effective local configuration.
- Algorithms actually negotiated during connections.

Do not treat these as interchangeable.

Evaluate each material recommendation against:

- Cryptographic strength.
- Post-quantum resistance.
- Mathematical diversity.
- Implementation maturity.
- Side-channel resistance.
- Compatibility.
- Supply-chain security.
- Recoverability.
- Performance.
- Operational complexity.
- Maintainability.
- Crypto agility.

A larger key or higher NIST security category does not automatically imply a better operational security outcome.

Cite authoritative sources and relevant release versions for material recommendations.

Do not invent algorithm names, configuration directives, supported features, or release dates.

If external research is unavailable, explicitly report which recommendations remain unverified.

## 9. Phase A — Audit requirements

### 9.1. Repository inventory

Inspect:

- Repository architecture.
- Applicable `AGENTS.md` files.
- Existing documentation.
- Package management.
- Provisioning entry points.
- Configuration ownership.
- Existing SSH and cryptographic configuration.
- Existing testing strategy.
- Supported macOS versions and architectures.
- Existing machine-specific configuration mechanisms.
- Existing rollback mechanisms.

Determine which files are generated, declarative, manually maintained, or machine-specific.

Reuse existing abstractions.

Do not introduce unnecessary abstractions.

### 9.2. Operating system and package management

Determine:

- macOS version and architecture.
- Homebrew installation location.
- Installed cryptographic packages and versions.
- Available stable security updates.
- Package ownership and installation provenance.
- Effective executable resolution in interactive and non-interactive shells.
- PATH differences between terminal sessions, GUI applications, and automated jobs.
- Read-only status of FileVault, SIP, and relevant platform security controls.
- Relevant corporate management restrictions, where applicable.

Inspect applicable shell initialization and repository-managed configuration.

Identify conflicts between system-provided and Homebrew-provided tooling.

Do not assume that installing a Homebrew formula changes the executable used by every application.

### 9.3. OpenSSH inventory

Identify relevant implementations of:

- `ssh`
- `ssh-keygen`
- `ssh-agent`
- `ssh-add`
- `scp`
- `sftp`

For each implementation, determine where applicable:

- Executable path.
- Version.
- Installation provenance.
- Supported key exchange algorithms.
- Supported host key algorithms.
- Supported user authentication algorithms.
- Supported signature algorithms.
- Supported ciphers.
- Supported MAC algorithms.
- Default cryptographic policy.
- Hybrid post-quantum capabilities.
- Relevant security fixes.
- Known compatibility limitations.

Use capability detection rather than relying exclusively on version numbers.

Verify that the selected SSH client and related utilities form a compatible toolchain.

Investigate whether Apple-specific functionality is lost when switching to upstream OpenSSH.

### 9.4. SSH configuration

Inspect relevant configuration sources:

- System SSH client configuration.
- User SSH client configuration.
- Included configuration files.
- Host-specific configuration.
- Match rules.
- Repository-managed configuration.
- Effective configuration for relevant host aliases.

Account for OpenSSH configuration precedence and first-value semantics.

Use effective configuration inspection with `ssh -G` where appropriate.

Before evaluating configuration, inspect potentially executable directives such as `Match exec`.

Do not execute arbitrary commands discovered in existing configuration files.

Identify:

- Explicit algorithm allowlists that unintentionally disable newer algorithms.
- Deprecated or unnecessarily weak algorithms.
- Unexpected fallback behavior.
- Overly permissive host key verification.
- Agent forwarding.
- Identity selection behavior.
- Excessive authentication attempts caused by agent-loaded identities.
- ProxyJump and ProxyCommand dependencies.
- Connection multiplexing.
- Existing compatibility exceptions.
- Security warning configuration.
- Conflicts between generated and manually maintained configuration.

Do not automatically establish network connections.

### 9.5. Existing SSH identities

Inventory existing identities using public keys and non-sensitive filesystem metadata.

For each identifiable key, determine where safely possible:

- Key type.
- Public key fingerprint.
- Key size or algorithm parameters.
- File ownership.
- Filesystem permissions.
- Whether it is hardware-backed.
- Whether a corresponding public key file exists.
- Associated configuration references.
- Whether it is known to the currently active SSH agent.
- Potential usage or compatibility dependencies.

If a property cannot be determined without exposing private key material or requiring a passphrase, report it as unknown.

Do not attempt to discover passphrases.

Do not assume that an old key is unused merely because it is not loaded into an agent.

Identify obsolete or weak credentials as future migration candidates.

Do not modify them.

### 9.6. SSH agent and Keychain

Determine:

- Which SSH agent is active.
- How `SSH_AUTH_SOCK` is configured.
- Whether multiple agents coexist.
- Whether the active agent supports the proposed hybrid key type.
- Whether Apple-specific SSH configuration options are used.
- Whether `UseKeychain` and `AddKeysToAgent` are configured.
- Compatibility differences between Apple and upstream OpenSSH.
- Whether GUI applications and terminal sessions use the same agent.
- Whether agent sockets are accessible to containers, development environments, or AI agents.

Evaluate:

- Agent socket exposure.
- Key caching duration.
- Per-use confirmation.
- Destination constraints where supported.
- Agent forwarding risks.
- Separation of personal and automated credentials.
- Agent lifecycle management.
- Behavior after logout, reboot, and application restart.

Do not read Keychain passwords or private credentials.

Do not replace or reconfigure the active agent without explicit approval.

Do not automatically load newly generated keys into a persistent agent or Keychain.

Do not expose newly generated personal identities to AI agents or containers by default.

### 9.7. Git and development tooling

Inspect relevant SSH integration for:

- Git.
- GitHub CLI, if installed.
- IDEs and developer tools, where safely discoverable.
- Automation tools.
- Containerized development environments.
- Coding agents.

Check for:

- `core.sshCommand`.
- `GIT_SSH`.
- `GIT_SSH_COMMAND`.
- SSH signing configuration.
- Hardcoded paths to system SSH binaries.
- Alternative SSH implementations.
- Agent forwarding into containers.
- Embedded SSH libraries.

Determine whether updating the interactive SSH client would actually affect these workflows.

Do not modify Git remote URLs, existing signing identities, account settings, or remote repositories.

### 9.8. TLS client tooling

Inventory relevant TLS implementations and consumers.

Include, where applicable:

- OpenSSL.
- LibreSSL.
- Apple-provided TLS implementations.
- curl.
- Git HTTPS transport.
- Go TLS implementations.
- Python SSL implementations.
- Node.js TLS implementations.
- Other relevant installed development runtimes.

Determine:

- Effective TLS library versions.
- TLS 1.3 support.
- Hybrid post-quantum key exchange support.
- Supported TLS groups.
- Availability of ML-KEM and ML-DSA.
- Relevant configuration overrides.
- Potentially obsolete TLS libraries.
- Trust store dependencies.
- Whether runtime applications actually use the inspected libraries.

Do not globally replace TLS libraries.

Do not force strict TLS policies across all applications.

Do not confuse installation of a newer OpenSSL version with migration of existing software to that version.

### 9.9. Related cryptographic tooling

Perform a limited read-only assessment of installed:

- age.
- age-plugin-yubikey.
- GnuPG.
- KeePassXC, if present.
- Relevant password management integrations.

Report available post-quantum capabilities and potential future migration considerations.

Do not inspect their secret databases, private keys, encrypted archives, or recovery material.

Do not modify their configuration or identities.

Do not interact with or reconfigure YubiKey devices.

## 10. Desired SSH cryptographic baseline

Treat the following as candidate requirements, not unquestionable implementation instructions.

Verify current upstream recommendations, stable implementation support, and compatibility before selecting the final policy.

### 10.1. Key exchange

Prefer stable hybrid post-quantum key exchange.

Evaluate:

- `mlkem768x25519-sha256`
- `sntrup761x25519-sha512`
- `sntrup761x25519-sha512@openssh.com`
- Any stronger standardized and stable alternatives supported by upstream OpenSSH at execution time.

Preserve compatibility with existing destinations.

Do not globally enforce a PQC-only allowlist during this phase.

Prefer secure upstream defaults when they already satisfy the desired policy.

Do not freeze a static algorithm list unnecessarily if doing so prevents future security improvements.

Distinguish between preference, capability, and enforcement.

If a strict policy is recommended for future managed hosts, document it separately without activating it for existing destinations.

### 10.2. Host authentication

Evaluate stable hybrid post-quantum host authentication algorithms.

The expected current candidate is:

`ssh-mldsa44-ed25519`

Verify actual stable support.

Do not reject existing trusted classical host keys during this phase.

Do not change existing host trust relationships.

Do not treat a classical authenticated connection as sufficient independent evidence of a new host key's authenticity under a threat model that assumes classical signatures are already compromised.

### 10.3. User authentication

Evaluate the strongest suitable stable upstream-supported hybrid post-quantum SSH identity type.

The expected current candidate is:

`mldsa44-ed25519`

Verify that it uses the stable, non-experimental signature format.

Investigate stronger standardized alternatives if they are actually supported by the installed stable implementation.

Do not introduce custom builds or experimental algorithms solely to obtain larger cryptographic parameters.

Do not remove existing classical authentication capabilities.

### 10.4. Symmetric encryption

Evaluate support and defaults for:

- AES-256-GCM.
- ChaCha20-Poly1305.

Prefer authenticated encryption.

Evaluate other upstream-supported algorithms against actual security and compatibility requirements.

Do not add redundant MAC restrictions where AEAD already provides message authentication.

Do not weaken compatibility without identifying a concrete security benefit.

### 10.5. Additional SSH protections

Evaluate:

- Strict host key verification.
- Host-specific identity selection.
- Disabling unnecessary agent forwarding.
- Security warnings for classical-only key exchange.
- Secure file and directory permissions.
- Appropriate agent lifetime.
- Per-use confirmation policies.
- Destination constraints.
- Separation of personal and automated identities.
- Explicit compatibility exceptions.

Do not apply blanket restrictions that break existing workflows.

## 11. New SSH identity generation

Production identity generation must occur during Phase D only.

Requirements:

- Use a trusted stable OpenSSH implementation.
- Verify actual algorithm support before generation.
- Use an explicit executable path.
- Use a distinct filename that cannot collide with an existing identity.
- Use a machine-specific, non-sensitive identifier in the filename and comment.
- Do not include unnecessary personal information.
- Generate independent keys on every machine.
- Never copy an existing private identity from another machine.
- Use restrictive filesystem permissions and an appropriate umask.
- Require a strong passphrase.
- Require the user to enter the passphrase directly through a trusted interactive terminal outside the agent's secret-handling context.
- Do not capture or transmit the passphrase.
- Do not store the passphrase in scripts, command arguments, environment variables, repository configuration, or agent context.
- Use a suitably strong private-key KDF configuration.
- Evaluate unlock latency before choosing excessively expensive KDF parameters.
- Treat `ssh-keygen -a 100` as a candidate baseline for private-key protection, not an increase in signature algorithm strength.
- Do not overwrite an existing file under any circumstances.
- Do not automatically create another key on every provisioning run.

Prefer an explicit credential-generation operation separate from normal provisioning.

If a compatible machine-specific identity already exists, validate its presence and report it rather than replacing it.

If the agent execution environment cannot provide a trustworthy interactive terminal for passphrase entry, provide the exact command for the user to execute manually.

Never work around that limitation by creating an unencrypted private key.

Validate the generated identity locally.

Where supported, perform a local sign-and-verify test using non-sensitive test data.

Do not contact remote hosts to validate the new identity.

Do not register or deploy the new public key.

Do not automatically load the new private key into an SSH agent.

The private key must remain local to the machine.

Only the public key and its fingerprint may be included in a local migration handover, subject to the previously defined metadata-handling constraints.

If different identity types are required for compatibility with specific destinations, document this as a future migration decision rather than automatically generating unnecessary credentials.

## 12. Repository implementation requirements

Implement approved changes using the existing repository structure and conventions.

Requirements:

- Separate declarative configuration from machine-specific secret material.
- Separate credential lifecycle operations from ordinary provisioning.
- Ensure repeated provisioning runs are idempotent.
- Never regenerate or replace an existing credential automatically.
- Keep device-specific identities outside version control.
- Do not commit public keys automatically.
- Do not introduce a new configuration framework.
- Avoid unnecessary abstractions and duplicated configuration.
- Prefer maintainable secure defaults over fragile hardcoded algorithm inventories.
- Detect unsupported algorithms and report them explicitly.
- Preserve compatibility with supported macOS versions.
- Avoid hardcoded Homebrew installation paths when reliable discovery is available.
- Preserve existing ownership boundaries between generated and manually maintained configuration.
- Validate candidate configuration before activation.
- Make configuration changes atomic where practical.
- Provide a reversible application procedure.
- Preserve unrelated local configuration.
- Avoid silently replacing user-maintained configuration.
- Fail safely when unexpected existing state is detected.
- Keep implementation limited to explicitly approved cryptographic improvements.

Document the rationale for each explicitly managed cryptographic policy.

Avoid introducing configuration solely because an option exists.

Do not create permanent abstractions for speculative future requirements.

## 13. Audit and implementation plan format

The Phase A planning artifact must be a standalone implementation contract.

It must contain the following sections.

### 13.1. Executive summary

Summarize:

- Current security posture.
- Most important verified weaknesses.
- Immediate improvement opportunities.
- Material uncertainties.
- Recommended implementation scope.

### 13.2. Current state inventory

For each relevant component, include:

- Component.
- Current version.
- Effective executable or library.
- Supported cryptographic capabilities.
- Effective configuration.
- Relevant findings.

Sanitize sensitive machine-specific information.

### 13.3. Findings

Assign stable identifiers to findings.

For each finding, include:

- Identifier.
- Severity.
- Confidence.
- Evidence.
- Threat or failure scenario.
- Preconditions.
- Practical impact.
- Recommended mitigation.
- Compatibility implications.
- Implementation complexity.
- Rollback considerations.

Distinguish verified findings from hypotheses and unknowns.

Do not assign arbitrary numerical risk scores without a defensible methodology.

### 13.4. Threat model

Describe:

- Assets.
- Trust boundaries.
- Relevant adversary capabilities.
- Threats mitigated by the proposed changes.
- Threats not mitigated by the proposed changes.
- Assumptions.
- Residual risks.

### 13.5. Proposed target state

Describe the proposed client-side cryptographic baseline.

Explain why each material decision is appropriate.

Document rejected alternatives where relevant.

Distinguish decisions requiring implementation now from decisions deferred to later infrastructure phases.

### 13.6. Exact implementation scope

Identify:

- Packages to install or update.
- Configuration files to create or modify.
- Repository files to create or modify.
- Existing configuration ownership.
- Expected local state changes.
- Required user interactions.
- Required permissions.
- Compatibility exceptions.
- Explicit non-goals.

Separate repository implementation from local machine application.

### 13.7. Ordered implementation plan

For each implementation step, include:

- Stable step identifier.
- Purpose.
- Preconditions.
- Expected changes.
- Security properties.
- Dependencies.
- Verification procedure.
- Failure behavior.
- Rollback procedure.

The plan must be executable by a fresh Codex session without access to the original conversation.

Avoid vague steps such as "improve SSH security."

Specify concrete changes and expected outcomes.

### 13.8. Compatibility matrix

Assess relevant compatibility implications for:

- Supported macOS versions.
- Apple-provided OpenSSH.
- Homebrew-provided OpenSSH.
- SSH agents.
- macOS Keychain.
- Git and GitHub.
- IDEs.
- Containers.
- Automation tools.
- Existing SSH destinations.

Record untested compatibility as unverified.

### 13.9. Verification and acceptance criteria

Define concrete verification procedures for every material requirement.

Distinguish automated tests, local integration tests, and manually verified operations.

Document which verification procedures require network access or user interaction.

### 13.10. Rollback

Define rollback procedures for each approved configuration or package change.

Do not promise automatic package downgrades unless a reliable and tested mechanism exists.

Prefer an architecture in which the previous client configuration and system-provided SSH remain available.

Rollback must not delete newly generated or existing credentials.

### 13.11. Deferred findings

Record findings related to:

- Hardware security keys.
- Remote infrastructure.
- Server-side SSH.
- TLS servers.
- PKI.
- OpenBao.
- Backup encryption.
- Credential rotation.
- Recovery architecture.

Do not implement deferred findings.

### 13.12. Sources

Provide authoritative source links and relevant release versions supporting material recommendations.

### 13.13. Open decisions

Identify decisions requiring explicit user approval.

Do not silently resolve material security, compatibility, or architectural trade-offs.

## 14. Implementation contract

Once explicitly approved, the planning artifact becomes the authoritative implementation contract.

The implementation agent must:

1. Read the original task specification.
2. Read the approved plan.
3. Verify that its assumptions still hold.
4. Inspect the current repository state.
5. Implement only approved changes.
6. Preserve all documented invariants.
7. Record implementation results separately.
8. Maintain traceability between requirements, changes, and verification.

If a material deviation becomes necessary:

1. Stop the affected implementation step.
2. Explain the discovered problem.
3. Explain why the approved plan is insufficient.
4. Propose the minimal necessary change.
5. Describe compatibility and security implications.
6. Wait for explicit user approval.

Do not modify the approved plan to retrospectively justify an implementation decision.

Do not resolve a failing test by weakening an acceptance criterion.

Do not remove a security requirement merely because it complicates implementation.

## 15. Testing requirements

Prefer small, meaningful tests.

Test externally observable behavior and security properties.

Do not create brittle tests that duplicate the complete implementation or hardcode transient upstream defaults.

Verify where applicable:

- Capability detection.
- Unsupported algorithm handling.
- Configuration generation.
- Configuration precedence.
- Idempotent provisioning.
- Preservation of existing files.
- Protection against accidental credential replacement.
- Failure behavior.
- Rollback behavior.
- File and directory permissions.
- Safe handling of existing conflicting state.

Use isolated temporary directories for tests.

Do not execute tests against production credentials or live remote infrastructure.

Do not generate production private keys as test fixtures.

Do not modify the actual SSH agent or Keychain during automated tests.

Do not claim that a remote connection negotiates post-quantum cryptography unless actual negotiation has been observed in an explicitly authorized test.

## 16. Implementation results artifact

The Phase B and Phase D results artifact must record:

- Approved plan reference.
- Implemented step identifiers.
- Changed files.
- Summary of each change.
- Relevant implementation decisions.
- Tests executed.
- Verification commands.
- Sanitized verification results.
- Approved deviations.
- Failed or incomplete steps.
- Unexpected findings.
- Remaining limitations.
- Rollback availability.
- Local application status.

Distinguish repository implementation from actual workstation application.

Do not report repository implementation as evidence that the local machine has already been configured.

## 17. Independent security review

Phase C must be performed in a fresh agent session.

The reviewer receives:

- Original task requirements.
- Approved implementation plan.
- Repository diff.
- Implementation results.
- Test results.

The reviewer must independently evaluate:

- Security correctness.
- Cryptographic policy correctness.
- Scope compliance.
- Preservation of credentials.
- Preservation of trust relationships.
- Configuration precedence.
- Executable resolution.
- SSH agent compatibility.
- Keychain compatibility.
- Secret handling.
- Idempotency.
- Failure behavior.
- Rollback.
- Maintainability.
- Unnecessary complexity.
- Supply-chain implications.
- Test quality.
- Traceability to acceptance criteria.

Explicitly investigate whether the implementation weakens an existing control.

Explicitly investigate whether the implementation can accidentally overwrite or expose a credential.

Explicitly investigate whether tests provide independent evidence or merely reproduce implementation assumptions.

Do not treat successful tests as sufficient proof of security.

Do not modify the implementation or approved plan.

Produce a separate review artifact.

For each review finding, include:

- Finding identifier.
- Severity.
- Evidence.
- Affected file or operation.
- Failure scenario.
- Security or operational impact.
- Recommended remediation.
- Whether the finding blocks local application.

Conclude with one verdict:

- APPROVED
- APPROVED WITH NON-BLOCKING FINDINGS
- BLOCKED

A BLOCKED verdict prohibits Phase D until remediation is implemented and reviewed again.

## 18. Local application requirements

Before applying the reviewed implementation:

1. Verify that explicit user approval has been obtained.
2. Verify that the reviewed implementation has not changed materially.
3. Verify that no blocking review findings remain.
4. Verify current machine state and relevant assumptions.
5. Verify that required rollback mechanisms are available.
6. Inspect existing configuration ownership.
7. Confirm that no existing credentials will be replaced.

Apply only approved changes.

Use the repository's normal provisioning mechanisms.

Do not perform undocumented manual changes.

Verify each material step before continuing.

If unexpected local state is encountered, stop rather than silently reconciling it.

Generate the new machine-specific hybrid SSH identity only after the required tooling and configuration have been verified.

Require trusted interactive passphrase entry.

Do not deploy the public key or modify remote services.

Preserve existing access paths.

If remote compatibility cannot be verified without exceeding the approved scope, report it as unverified.

## 19. Final independent verification

Phase E must evaluate the actual machine state, not merely the repository implementation.

Verify at distinct levels:

1. Installed software capabilities.
2. Configured cryptographic policy.
3. Effective configuration after precedence and matching rules.
4. Actual executable selection by relevant applications.
5. Local functionality of newly generated identities.
6. Preservation of existing credentials and trust relationships.
7. Compliance with the approved implementation plan.

Verify that:

- Existing SSH identities remain unchanged.
- Existing host trust relationships remain unchanged.
- Existing SSH configuration remains compatible within tested scope.
- Existing agents remain operational.
- The selected OpenSSH implementation supports the desired hybrid algorithms.
- The new identity exists and uses the intended algorithm.
- The new identity is independent of existing identities.
- Key permissions are restrictive.
- Private-key encryption is enabled or explicitly verified through a trusted user-assisted procedure.
- Local signature verification succeeds where supported.
- No secrets have entered the repository.
- Repeated provisioning does not regenerate existing identities.
- No remote infrastructure has been modified.

Do not read private-key contents to perform verification.

Distinguish verified properties from user-confirmed and unverified properties.

Produce a final verification artifact with a clear verdict and remaining limitations.

## 20. Security invariants

All phases must preserve the following invariants.

INV-01: Existing credentials remain valid and unchanged.

INV-02: Existing host trust relationships remain unchanged.

INV-03: New credentials are additive, independent, and machine-specific.

INV-04: Provisioning never implicitly rotates or replaces credentials.

INV-05: Private key material never enters agent context.

INV-06: Remote infrastructure remains unchanged.

INV-07: Repeated provisioning is idempotent.

INV-08: Unsupported cryptography is explicitly reported.

INV-09: Existing security controls are not weakened.

INV-10: Applied configuration changes are verifiable and reversible within documented operational constraints.

INV-11: No approved implementation may silently expand its scope.

INV-12: The approved plan cannot be silently changed by implementation agents.

INV-13: Independent review precedes local application.

INV-14: Production credentials are generated only through explicitly authorized credential lifecycle operations.

INV-15: Failure to obtain a stronger algorithm never causes an undocumented downgrade.

INV-16: No hardware security key configuration is modified during this phase.

INV-17: The workflow remains executable across fresh agent sessions using persistent artifacts.

INV-18: Sensitive machine-specific audit data is not inadvertently published.

## 21. Acceptance criteria

The task is successful when:

- Local cryptographic tooling has been audited.
- Relevant stable security updates have been evaluated.
- An independently executable implementation plan has been produced and approved.
- Approved repository changes have been implemented.
- The implementation has passed independent security review.
- Approved configuration has been applied to the current machine.
- The client supports modern hybrid post-quantum SSH cryptography.
- A new independent, passphrase-protected hybrid SSH identity has been generated for the current machine.
- Existing identities and trust relationships remain intact.
- Existing workflows have not been intentionally broken.
- Relevant changes are reproducible through `devbox-setup`.
- Provisioning is idempotent.
- No private keys or credentials have entered version control or agent context.
- No remote infrastructure has been modified.
- No YubiKey configuration has been modified.
- Final independent verification has been completed.
- Remaining limitations and future migration requirements are documented.

## 22. Engineering principles

Security improvements must not create unnecessary operational fragility.

Do not optimize for:

- Number of enabled cryptographic algorithms.
- Number of modified files.
- Number of newly introduced abstractions.
- Amount of generated code.
- Apparent sophistication of the solution.

Optimize for:

- Defensible security properties.
- Minimal attack surface.
- Independent credentials.
- Reliable recovery.
- Explicit trust boundaries.
- Compatibility.
- Reproducibility.
- Maintainability.
- Crypto agility.
- Minimal implementation complexity.

Prefer secure upstream defaults where they satisfy the desired security properties.

Use the simplest approach that achieves the approved requirements.

Avoid speculative generalization.

Do not invent a framework to manage a small set of configuration files.

## 23. Initial execution instruction

Begin with Phase A only.

Read the repository instructions.

Inspect the repository and audit the local machine without modifying its configuration.

Research applicable stable upstream cryptographic capabilities.

Produce the persistent audit and implementation plan.

The original task specification and planning artifact must remain available to subsequent independent sessions.

Do not implement changes.

Do not install packages.

Do not generate SSH credentials.

Do not modify hardware security keys.

Do not contact or modify remote infrastructure.

Stop after presenting the planning artifact and its executive summary.

Wait for explicit user approval before proceeding to Phase B.
