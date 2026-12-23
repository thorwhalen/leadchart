# About this build

This documentation was built on **2026-12-23 18:47 UTC** from commit 33a0774 on branch main, for **leadchart 0.0.4** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 33a077406777e0e13f3ab9c046345ad7f3f12526 |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/leadchart  |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/leadchart                                                          |
| Run          | 51410576068                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 33a077406777e0e13f3ab9c046345ad7f3f12526 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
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

Latest release: 0.0.4, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/thorwhalen/leadchart && cd leadchart
git checkout 33a077406777e0e13f3ab9c046345ad7f3f12526
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
