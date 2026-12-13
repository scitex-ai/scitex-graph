# Changelog

## Unreleased

- Publish to PyPI when a `v*` tag on a commit on main is pushed; no manual dispatch is needed. Tests, the tag/version check and the tag-on-main check still run first; `workflow_dispatch` remains an optional re-run path.

## 0.2.0

- Add general directed and undirected graph topology operations.
- Validate releases across supported Python versions and publish through PyPI Trusted Publishing.

## 0.1.0

- Add path aggregation, node and edge exclusion, and retrieval of source paths.
- Export weighted directed graphs as JSON, CSV, and SVG.
