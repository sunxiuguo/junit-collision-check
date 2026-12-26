# Complementary local JUnit preflight with Qualflare

[Qualflare's `qf validate`](https://docs.qualflare.com/docs/cli/commands) checks whether reports parse and reports the number of tests, without logging in or uploading. JUnit Collision Check audits duplicate test identities separately. Neither is a replacement for the test runner's exit status.

From a source checkout, with Python 3.12+ (Expat 2.6+) and [qf 0.4.0](https://github.com/Qualflare/qualflare-cli/releases/tag/v0.4.0) already installed and reviewed (the example does not download or install qf):

```sh
python examples/qualflare-preflight/compare.py
# or specify the installed binary
python examples/qualflare-preflight/compare.py --qf /path/to/qf
```

The demonstration creates only fictional test reports in a disposable directory. It invokes `qf version`, `qf validate --format junit`, and the local JCC module. It uses a fresh temporary HOME/config and performs no login, collect, or upload.

| Synthetic input | qf validation exit | JCC exit |
| --- | ---: | ---: |
| Two distinct passing tests | 0 | 0 |
| Two distinct tests, one failed | 0 | 0 |
| Same classname/name, one passed and one failed | 0 | 1 |
| Same classname/name, both passed | 0 | 1 |
| Same name, different classnames | 0 | 0 |
| Truncated XML | 1 | 2 |

Verified locally on Linux amd64 (other OS environments were not tested), qf 0.4.0 and JCC source `d7c3c1e31193ba264a074109286b60cfcb17eafd`. This is complementary behavior, not a qf defect. It does not establish Qualflare's server-side grouping, missing-test detection, retry semantics or any actual hidden failure. Intended repeats may be legitimate; audit one intentional report population with the identity used by your workflow. A collision-free report is not a passing test run.

For real CI, run the existing parser validation and optional identity audit as separate steps after the tests have produced their reports. Preserve their exit statuses and the runner status independently. If a native reporter preserves the distinction you need, use that reporter rather than trying to reconstruct the information from JUnit XML.
