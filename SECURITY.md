# Security policy

SepsiScope is a research prototype. It is not a medical device and must not be used for
decisions about patients.

## Supported versions
Security fixes are made on `main` and released as the next version. Older tags are not patched.

## Reporting a vulnerability
Please report privately through GitHub: open this repository's **Security** tab and choose
**Report a vulnerability**. Do not open a public issue, discussion or pull request for a
security problem.

Please include the affected version or commit, steps to reproduce, the impact you expect,
and a suggested fix if you have one. Never include patient data, credentials or tokens.

## What to expect
This project is maintained on a best-effort basis. You will receive an acknowledgement, and
fixes will be credited in the release notes unless you prefer otherwise.

## Scope
In scope: the `sepsiscope` Python package and CLI, the local demo server (it binds to
127.0.0.1 only), the web demo, the CI workflow and the dependency pins.
Out of scope: the PhysioNet dataset itself; the clinical accuracy of predictions (see the
model card); vulnerabilities in third-party packages that are already public (please report
them upstream; Dependabot tracks them here).
