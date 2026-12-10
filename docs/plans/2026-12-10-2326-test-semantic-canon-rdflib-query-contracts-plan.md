---
title: RDFLib Semantic Query Smoke Tests - Plan
type: test
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# RDFLib Semantic Query Smoke Tests - Plan

## Goal Capsule

Maintainers can verify the eight RDFLib semantic queries offline with one focused pytest command. The task brief defines the `onto-4` slice of ROADMAP
§3.3 and §4.1. The worker delivers reviewed local commits and evidence to the orchestrator.

## Product Contract

### Summary

The eight queries under `queries/rdflib/` have example commands but no automated coverage on `935bc5a`. A query can still run after a regression drops a
projected field or a representative class relationship.

### Requirements

- R1. Execute all eight checked-in RDFLib query files against one parse of the checked-in Turtle.
- R2. Check each query's projected variable names and representative class relationships with unordered sets and subset assertions.
- R3. Document the focused pytest invocation beside the Python query example. Use the installed pytest and RDFLib environment offline.

## Planning Contract

### Key Technical Decisions

- KTD1. Use a module-scoped RDFLib graph fixture and locate the files from the test module so the suite can run from any working directory.
- KTD2. Use an explicit pytest case per query. Compare exact sets for projection names and require representative class IRI, label, and parent-label
  triples as subsets of the results. Allow extra rows, different result order, and duplicate rows.

## Implementation Units

### U1. Exercise the RDFLib queries

- **Goal** Cover R1 and R2 with `tests/test_rdflib_queries.py`.
- **Approach** Run the actual SPARQL text from each file against the shared graph, following KTD1 and KTD2.
- **Execution note** Write and run the characterization tests before changing the example documentation.
- **Test scenarios** Check the `class`, `label`, `definition`, and `parentLabel` projections for queries 01–07 and the three fields other than
  `definition` for query 08. Check Bishop under Clergy, Religious Brother under Male Religious, Sacraments of Initiation under Sacraments, Mass under
  Liturgy, Canon Law System under Religious Law System, Liturgy and Sacraments under Religious Events, Primary Canon under Document Types alongside
  Canon Law System in disambiguation, and representative edges from the Clergy, Sacraments, and Consecrated Persons branches in the hierarchy tree.
- **Verification** Pytest reports a distinct passing case for each of the eight files.

### U2. Document the focused command

- **Goal** Cover R3 in `examples/python/README.md`.
- **Dependencies** U1.
- **Approach** Place the repository-root command and its environment requirements after the semantic query examples.
- **Verification** Copy the documented command into the installed Python environment and run it from the repository root.

## Verification Contract

Run `scout_pytest "$SCOUT_REPOS/folio-insights/.venv/bin/python" tests/test_rdflib_queries.py` when the scout helper is available. The direct equivalent
uses the same interpreter with `-m pytest tests/test_rdflib_queries.py`. Run root-level `python -m pytest` and the documented `bun run lint:md` gate before
each commit as the offline environment permits. Compare failures with the base and record unavailable tools and exact results in the worker report.

## Definition of Done

One plan, eight passing query cases, and a documented focused invocation are ready in local commits. The untracked worker report names the commits and
verification results. The worker leaves the installed environments read-only.
