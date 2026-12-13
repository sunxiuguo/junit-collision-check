# Catch duplicate JUnit results after an otherwise green Jest run

On jest-junit 17.0.0, a string template can collapse two literal test names
into one report identity. Jest itself still executes both tests and succeeds.
A CI consumer such as GitLab may display only one of the duplicate tests.
This example uses synthetic test names, not the original reporter's project.

From your checkout of this repository, copy this directory to a scratch
directory and run the commands there. Set `CHECKOUT` to the absolute path of
this repository. Tested with Node.js 24 and Python 3.12. No services, CI
credentials, or uploaded reports are needed.

```sh
npm init -y
npm install --save-exact --ignore-scripts jest@30.5.2 jest-junit@17.0.0
MODE=collision node node_modules/jest/bin/jest.js --runInBand --no-cache
PYTHONPATH="$CHECKOUT" python3 -m junit_collision_check reports/collision.xml
```

Expected: Jest passes all four tests; the checker exits 1. The XML contains
four rows but three distinct `(classname, name)` identities.

For this reporter version, a function template avoids the replacement semantics:

```sh
MODE=function node node_modules/jest/bin/jest.js --runInBand --no-cache
PYTHONPATH="$CHECKOUT" python3 -m junit_collision_check reports/function.xml
```

Expected: four tests pass, four literal names survive, and the checker exits 0.
See [the reporter issue](https://github.com/jest-community/jest-junit/issues/299)
for context. The checker does not repair names and cannot detect a rewritten
name that remains unique. The function template fixes the generation in this example.
