# About this build

This documentation was built on **2026-12-22 03:48 UTC** from commit 6a030b9 on branch main, for **leadchart 0.0.2** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.0.2) is behind the latest release on PyPI (0.0.3): `pip install leadchart` gives newer code than these docs describe.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 6a030b99629136f803ef197df7d1237edd64f347 |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/leadchart  |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/leadchart                                                          |
| Run          | 50966012236                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 6a030b99629136f803ef197df7d1237edd64f347 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.26  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                           |
|---------------|---------------------------|
| theme         | auto (Sphinx theme furo)  |
| accent        | #7b3a7f                   |
| api_generator | autosummary               |
| ignore        | tests/, scrap/, examples/ |
| agent_outputs | true                      |
| aggregates    | md                        |
| ai_artifacts  | true                      |

## Package on PyPI

Latest release: 0.0.3, newer than the documented version (0.0.2).

## Reproduce

```bash
git clone https://github.com/thorwhalen/leadchart && cd leadchart
git checkout 6a030b99629136f803ef197df7d1237edd64f347
pip install "epythet==0.2.26"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
