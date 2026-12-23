# Test system

## Running tests, demos and benchmarks

Run `just tests` from the repository root to build openage and run the default tests.
For individual targets, [build openage](../building.md) first, then switch to the build directory.

```sh
cd bin
./run test --help
./run test -l
```

Run all `./run` examples below from this directory.
Copy the name printed by `-l`, omitting the type and description.

| Command | What runs |
|---|---|
| `./run test -a` | Default test suite |
| `./run test -a --have-assets` | Default suite plus tests that need game data |
| `./run test path::tests::flow_field` | One C++ test |
| `./run test path::tests::` | All tests with this prefix |
| `./run test testing.doctest.test` | All registered Python doctests |

Demos and benchmarks run separately from the test suite.
Use `-d` for a demo and `-b` for a benchmark.

## Registering a target

Add the fully qualified name to [testlist.py](/openage/testing/testlist.py) in the function for the target type below.
Register new source files in the corresponding `CMakeLists.txt`.
Run `just build` from the repository root, then check `./run test -l` in `bin/`.
The runner strips the `openage.` or `openage::` prefix when listing targets.

## Tests

A test checks behaviour without user interaction and returns normally on success.
For a bug fix, try the test before applying the fix to verify that it catches the bug.

### C++ tests

Write a parameterless `void` function in the `openage` namespace and register it in `tests_cpp()`.
For example, [the flow field test](/libopenage/pathfinding/tests.cpp) is registered with `yield "openage::path::tests::flow_field", "pathfinding"`.
The build generates the declaration for the test runner.

[testing.h](/libopenage/testing/testing.h) provides macros that throw `openage::testing::TestError` on failure.

| Macro | Check |
|---|---|
| `TESTEQUALS(left, right)` | The values compare equal. |
| `TESTEQUALS_FLOAT(left, right, epsilon)` | The values agree within the given tolerance. |
| `TESTTHROWS(expr)` | The expression throws `openage::error::Error` or a derived exception. |
| `TESTFAIL`, `TESTFAILMSG(message)` | Fail unconditionally, optionally with a message. |

### Python tests

Write a function that takes no arguments and register it in `tests_py()`.
Use [assert_value and assert_raises](/openage/testing/testing.py) to report failures as `TestError`.
See [the converter tests](/openage/convert/processor/conversion/aoc/tests.py) for an example.

If a test needs game assets, add a condition as the third item in the registration tuple.
For example, the CAB extraction test uses `lambda env: env["has_assets"]` to skip it in the default suite.

### Python doctests

For small examples, put the expected result in the function's docstring as in [clamp](/openage/util/math.py).
Add the module name to `doctest_modules()`, for example `yield "openage.util.math"`.
The runner collects the examples in that module under `testing.doctest.test`.

## Demos

Use a demo to exercise a feature on its own.

### Python demos

Register a function that accepts one list of arguments in `demos_py()`.
Everything after the demo name is passed to that function.
For example, this passes `["0"]` to [the simulation demo](/openage/gamestate/tests.pyx).

```sh
./run test -d gamestate.tests.simulation_demo 0
```

### C++ demos

Register a parameterless `void` function and a description in `demos_cpp()`.
If the demo needs arguments, parse them in a Python or Cython demo and call C++ through the [Python interface](pyinterface.md).

## Benchmarks

A benchmark measures repeated calls to a function.
Use a separate test to check the result of that function.
The example functions below sleep to demonstrate the runner.
Their timings tell you nothing about engine performance.

```sh
./run test -b testing.benchmark.benchmark_test_function
./run test -b test::benchmark
```

Each output row describes one batch.
The runner starts with one call and doubles the number of calls in successive batches.
The final row reports the total number of calls, total time and average time per call across all batches.
See [benchmark.py](/openage/testing/benchmark.py) for the stopping conditions.

### Adding a benchmark

1. Write a Python function that takes no arguments or a C++ `void` function with no parameters in the `openage` namespace.
   Keep the workload repeatable because the runner calls the same function many times in one process.
2. In `testlist.py`, add a pair containing the fully qualified name and a description to `benchmark_py()` or `benchmark_cpp()`.
   The C++ benchmark above is registered as `yield ("openage::test::benchmark", "Test the benchmark")`.
3. Rebuild with `just build` from the repository root.
   In `bin/`, use `./run test -l` to find the new name and pass it to `./run test -b`.
   The runner omits the `openage.` or `openage::` prefix from the listed name.
