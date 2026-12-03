# CI reference for the redesign

The [historical workflow](legacy-build.yml) records how the previous release
built wheels on Linux, macOS, and Windows and published them to PyPI.
It is kept outside the GitHub Actions workflow directory.

For the experimental branch, start by checking out the bundled `libswe`
submodule, selecting Python 3.10 or later, and running the CMake build and
CTest on all three platforms:

```sh
git submodule update --init libswe
cmake -S . -B build
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
```

The build and test setup is described in the
[installation guide](../docs/programmers_manual/installation.rst).

## Release versioning

The `pyswisseph` distribution follows the versioning convention documented
in `setup.py` on `master`. Use `X.XX.XX.N`, where `X.XX.XX` is the bundled
libswe version and `N` is the wrapper release increment. Append `.devK`
for a numbered development release. For example, the first wrapper release
for libswe `2.10.04` is `2.10.04.1`, and its first development release is
`2.10.04.1.dev0`.

Configure the future release workflow to publish a stable release to PyPI
when a tag such as `v2.10.04.1` is pushed, and a development release when a
tag such as `v2.10.04.1.dev0` is pushed. Declare the distribution version
in the packaging configuration and verify that it matches the tag before
publishing. Compare the versions after removing the tag's `v` prefix and
applying Python packaging version normalization.

At runtime, `swisseph.__version__` is the wrapper's `YYYYMMDD` date as an
integer, and `swisseph.version()` returns the bundled libswe version.

## Future GitHub Pages deployment

Use a dedicated `.github/workflows/docs.yml` on Linux. Check out the
`libswe` submodule, select Python 3.10 or later, and build the C extension
with CMake using that interpreter. Sphinx imports the compiled package to
generate the API reference, constants catalogue, and pydoc pages.

Install Sphinx and run this command from the repository root with a
single-configuration build:

```sh
PYTHONPATH=build python3 -m sphinx -b html -n -W --keep-going docs docs/_build/html
```

Upload `docs/_build/html` as the Pages artifact. The `experimental` branch
can validate the docs build before any public deployment.

When Pages is enabled with GitHub Actions as its source, use a separate
deploy job that depends on the docs build. Give the deploy job
`pages: write` and `id-token: write` permissions and use the `github-pages`
environment. See the [GitHub Pages workflow guide](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).
