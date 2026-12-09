# Compare parameterized-test identities in Gradle and JUnit Console XML

Use this example if your CI publishes Gradle JUnit XML and you want to know
whether passing parameterized invocations remain distinguishable in the report.
[Gradle #39079](https://github.com/gradle/gradle/issues/39079) and
[JUnit #6041](https://github.com/junit-team/junit-framework/issues/6041) describe
the reporting workflow. The fixture here is original synthetic Java code.

The same 11 invocations pass in each arm. Gradle runs a real `Test` task;
JUnit Console runs the same compiled classes in the control. The third arm
changes only method display names, to show where that workaround stops helping.

| Producer | Test records | Unique identities | Duplicate records | Audit exit |
| --- | ---: | ---: | ---: | ---: |
| Gradle 9.9.3 defaults | 11 | 6 | 5 | 1 |
| JUnit Console 6.1.3 | 11 | 11 | 0 | 0 |
| Gradle 9.9.3, explicit method names | 11 | 9 | 2 | 1 |

The counts use this checker's `--identity gitlab --scope file` profile.
[GitLab documents](https://docs.gitlab.com/ci/testing/unit_test_reports/)
that duplicate test names can be omitted, but this example does not upload a
report or verify a hosted CI consumer. It covers default, unmerged XML, not
[merged reruns](../gradle-merged-boundary/), and it doesn't repair or normalize
reports. If you see collisions in your own report, keep test-runner failures
and report-identity failures separate and audit the XML you actually upload.

## Run locally

Verified on Linux with a full JDK 21 and Python 3.12+ (Expat 2.6.0 or newer).
Download the [official Gradle 9.9.3 ZIP](https://downloads.gradle.org/distributions/gradle-9.9.3-bin.zip)
and [JUnit Console Standalone 6.1.3 JAR](https://repo.maven.apache.org/maven2/org/junit/platform/junit-platform-console-standalone/6.1.3/junit-platform-console-standalone-6.1.3.jar).
From the repository root:

```sh
python3 examples/gradle-parameterized-identity/verify.py \
  --gradle-zip /path/to/gradle-9.9.3-bin.zip \
  --junit-jar /path/to/junit-platform-console-standalone-6.1.3.jar
```

The verifier checks both SHA-256 pins before extracting or executing either
artifact, then runs Gradle offline with an isolated user home. It compiles with
the JDK compiler module, not Gradle toolchain discovery, and checks the three
sets of native XML. The generated reports stay in a temporary directory and
are removed on exit. There are no account credentials or Python packages to
install. The verifier exits successfully when all three expected audit outcomes
match, including the two intentional audit failures above.
