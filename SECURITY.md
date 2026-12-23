# Security policy

Disarray is an alpha compiler/runtime. Its VM policy modes are not an operating
system sandbox, and the native C / JavaScript outputs do not currently enforce
all VM policy restrictions. Do not execute untrusted programs with elevated
permissions or assume `--safe` provides process isolation.

For security-sensitive reports, avoid publishing exploit details in public
issues. Use the repository owner's private GitHub security reporting channel
when it is enabled; otherwise contact the maintainer privately.

The project scope is defensive and authorized security work. Contributions
must not add covert agents, stealth, credential theft, policy bypass, or
unauthorized remote command execution.

See [`docs/SECURITY.md`](docs/SECURITY.md) and
[`docs/P0_SECURITY_REVIEW.md`](docs/P0_SECURITY_REVIEW.md) for implementation
limitations and the current review baseline.