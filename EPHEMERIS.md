# Ephemeris data

Kerykeion uses LibEphemeris to calculate planetary and lunar positions from [NASA/JPL ephemerides](https://ssd.jpl.nasa.gov/doc/de440_de441.html). LibEphemeris stores precomputed coefficients in `.leb2` files. Coverage varies by object, date and data profile.

## Check a file

Each `leb2.json` inventory lists the files available in a tested build. The `precision_tier` field identifies the configured profile. To check a matching file, compare its size in bytes and SHA-256 with that entry. For example, on macOS run `shasum -a 256 extended_core.leb2` in the folder containing that file. No download is needed to call the hosted API.

## LibEphemeris 5.1.0 verification records

These records describe local builds using packages from PyPI, not a deployment report. The coefficient files match the earlier builds below. The dependency inventories distinguish the complete lock from packages installed in the macOS ARM64 development environment. A list of available files does not identify which files a calculation used.

| API | Kerykeion | LEB2 files | Dependencies |
| --- | --- | --- | --- |
| v3 | 3.5.1 | [Files](transparency/v3/pypi-5.1.0-20261231/leb2.json) | [Inventory](transparency/v3/pypi-5.1.0-20261231/dependencies.cdx.json) |
| v4 | 4.27.1 | [Files](transparency/v4/pypi-5.1.0-20261231/leb2.json) | [Inventory](transparency/v4/pypi-5.1.0-20261231/dependencies.cdx.json) |
| v5 | 5.13.1 | [Files](transparency/v5/pypi-5.1.0-20261231/leb2.json) | [Inventory](transparency/v5/pypi-5.1.0-20261231/dependencies.cdx.json) |
| v6 | 6.1.3 | [Files](transparency/v6/pypi-5.1.0-20261231/leb2.json) | [Inventory](transparency/v6/pypi-5.1.0-20261231/dependencies.cdx.json) |
| v6.1 | 6.1.3 | [Files](transparency/v6.1/pypi-5.1.0-20261231/leb2.json) | [Inventory](transparency/v6.1/pypi-5.1.0-20261231/dependencies.cdx.json) |

## Local verification records

These inventories describe tested builds, not a scan of running servers. They do not establish which files a particular calculation read.

| API | LEB2 files | Dependencies |
| --- | --- | --- |
| v3 | [Extended core](transparency/v3/local-a-20261230/leb2.json) | [Inventory](transparency/v3/local-a-20261230/dependencies.cdx.json) |
| v4 | [Medium core and asteroids](transparency/v4/local-a-20261230/leb2.json) | [Inventory](transparency/v4/local-a-20261230/dependencies.cdx.json) |
| v5 | [Extended groups](transparency/v5/local-a-20261230/leb2.json) | [Inventory](transparency/v5/local-a-20261230/dependencies.cdx.json) |
| v6 | [Base, medium and extended](transparency/v6/local-a-20261230/leb2.json) | [Inventory](transparency/v6/local-a-20261230/dependencies.cdx.json) |
| v6.1 | [Base, medium and extended](transparency/v6.1/local-a-20261230/leb2.json) | [Inventory](transparency/v6.1/local-a-20261230/dependencies.cdx.json) |

Each CycloneDX inventory describes a dependency lock. Its `astrologer:profile` property identifies the environment used for comparison; `astrologer:observed-in-profile` distinguishes packages observed in that profile from other locked packages. See [licensing](LICENSING.md) for the distinction between hosted access and distributing software.
