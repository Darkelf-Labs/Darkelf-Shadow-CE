# Private Apple Silicon CI bridge

Public main pushes delegate required macOS validation to
Darkelf-Labs/Darkelf-Build-Infrastructure. The Ubuntu orchestrator dispatches
the exact public main commit, waits for the trusted ARM64 runner and verifies
its completed job, source identity and artifact checksums. The original
macOS check names depend on this result.

Public pull requests remain on GitHub-hosted runners; existing identical-tree
validation reuse (where applicable) remains intact. Explicit release,
scheduled and preview workflows keep their existing runner selection.
The private runner must be isolated from personal credentials and production
signing keys, and its repository must remain private.

The orchestrator uses DARKELF_PRIVATE_ACTIONS_TOKEN only in the
darkelf-private-macos-ci environment, restricted to branch main.
Use a fine-grained token with Actions read/write and metadata read access
only to the private infrastructure repository. Never use a personal
full-repository token, signing credentials, or an unrestricted repo secret.
The orchestrator never checks out or executes application source.

Private artifacts are CI validation evidence, not production releases.
They remain private and are not republished by the bridge.
A failed, canceled, timed-out or unverifiable private run fails the related
public check. If main advances before private checkout, the obsolete run
must fail rather than build the wrong SHA. A newly pushed commit gets a
fresh run. Existing historical public runs are not retroactively rewritten.

To investigate a public failure, inspect the private validation run number
in the public job summary and use the private infrastructure Actions logs.

The delegated macOS wheel is not uploaded as a public release recovery
artifact. Use the existing explicit main build-only workflow to produce
all four release-recovery wheels. Existing release provenance and required
validation checks remain active.
