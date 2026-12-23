# About this build

This documentation was built on **2026-12-23 13:11 UTC** from commit 2bc6a87 on branch main, for **leadchart 0.0.3** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 2bc6a877d29fa81781d46c4428a2647e9c9347e4 |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/leadchart  |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/leadchart                                                          |
| Run          | 51340354830                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 2bc6a877d29fa81781d46c4428a2647e9c9347e4 (in the history of the built commit) |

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

Latest release: 0.0.3, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/thorwhalen/leadchart && cd leadchart
git checkout 2bc6a877d29fa81781d46c4428a2647e9c9347e4
pip install "epythet==0.2.26"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
