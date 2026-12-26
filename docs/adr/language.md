# Continue with Blood and retain Go as the alternative

Use Blood for Revy while the local reviewer meets its [behavior and resource requirements](../requirements.md). Keep Go as the first alternative. A rewrite needs a concrete reason and the same terminal workloads for comparison.

| Concern | Blood | Go |
| --- | --- | --- |
| Reading and changing code | Explicit service requirements, ownership checks and value types help trace effects. Ownership and provider wiring add concepts to learn. | Small language, explicit errors and mature tooling make changes easy to review. Nil values and missing exhaustive matches need care. |
| Runtime | Native terminal grid, lexical highlighting and runtime allocation budgets fit the review loop. No garbage collector. | Garbage collection simplifies background jobs and lifetime management. Allocation rate and retained data need profiling. |
| Toolchain | Pin compiler and packages together. Pre-alpha API churn and ownership checker gaps make upgrades a maintenance risk. | Stable ecosystem, fast iteration, race detector, fuzzing and profiling. A Go port would need a new terminal integration. |
| Networking | Keep provider credentials and HTTPS in established clients. [Blood's security policy](https://github.com/anomalyco/blood/blob/dev/.github/SECURITY.md) warns about unaudited TLS and cryptography. | Mature standard HTTP and TLS libraries make direct provider integration easier. |

Reconsider Go if compiler regressions repeatedly interrupt development, native Linux or macOS support proves unreliable, or direct authenticated networking becomes essential. Keep the Git CLI, editor workflow, terminal tests and performance targets portable. Avoid maintaining two implementations in parallel.
