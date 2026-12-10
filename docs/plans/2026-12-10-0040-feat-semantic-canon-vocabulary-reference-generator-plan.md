---
title: Semantic Canon Vocabulary Reference Generator - Plan
type: feat
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Semantic Canon Vocabulary Reference Generator - Plan

## Goal Capsule

Readers can look up a Semantic Canon term by label or full IRI and see its asserted vocabulary metadata. Maintainers can regenerate the reference offline
from the checked-in Turtle. The worker delivers local commits and verification evidence to the orchestrator.

## Product Contract

### Summary

Generate a Markdown index and linked class and property pages for the vocabulary reference in ROADMAP §5.2.

### Problem Frame

The canonical Turtle contains the vocabulary but offers no browsable inventory of class definitions or property domains and ranges.

### Requirements

- R1. Document each named OWL class and each named object, datatype, or annotation property in the canonical Turtle with its full IRI, labels,
  and available definitions.
- R2. Show every asserted domain and range for each property with a missing-value marker when no assertion exists.
- R3. Define stable language fallback and ordering so independent runs produce identical UTF-8 Markdown.
- R4. Provide byte-parity tests for a multilingual, partially unlabeled fixture and for the canonical Turtle.

### Scope Boundaries

- This slice covers the class and property reference in ROADMAP §5.2. Usage examples, external vocabulary crosswalks, query changes, and inference
  are outside the requested scope.

## Planning Contract

### Key Technical Decisions

- KTD1. Parse `sources/ontology-semantic-canon.ttl` as local Turtle with RDFLib. Collect named declared terms and retain all applicable kinds on
  a property declared with multiple types.
- KTD2. Prefer exact English, then English subtags, then untagged text, then other languages. Break ties by language tag and lexical text.
  Use the full IRI for unlabeled terms. Show all available labels and SKOS definitions in stable order, with RDFS comments as a definition fallback.
- KTD3. Order entries by display label and then full IRI. Order named domain and range references by full IRI and identify any anonymous references
  without exposing parser-generated blank-node IDs. Put the index in `docs/vocabulary.md` and keep detail pages small enough to browse.

### High-Level Technical Design

The generator reads local Turtle, selects declared terms and their annotations, then emits an index and linked Markdown pages. Page boundaries follow the
sorted entries and a fixed UTF-8 byte budget.

## Implementation Units

### U1. Generate the vocabulary reference

- **Goal** Cover R1–R4 in `tests/test_vocabulary_reference.py` and `scripts/build_vocabulary.py`.
- **Approach** Exercise the generator through its command-line entry point with isolated output paths. Apply KTD1–KTD3.
- **Execution note** Write and run the fixture and canonical tests before implementing the generator.
- **Test scenarios** Reverse fixture triple order and compare every output byte. Check language priority and ties, unlabeled terms, definitions,
  duplicate property kinds, and multiple or absent domain and range assertions. Run two independent parses of the checked-in Turtle and compare outputs.
- **Verification** Run the named acceptance test using the installed offline RDFLib and pytest environment.

### U2. Publish the reference in the repository

- **Goal** Commit `docs/vocabulary.md` and the linked pages under `docs/vocabulary/`, with a README link.
- **Dependencies** U1.
- **Approach** Generate the checked-in pages using the default input and output. Put the regeneration command and language rules in the index.
- **Test scenarios** Verify the checked-in pages match a fresh canonical generation byte for byte.
- **Verification** Compare generated and checked-in files and verify that all index links resolve.

## Verification Contract

Run the supplied focused pytest target, using the direct Python invocation if the scout helper is unavailable. Before each commit run the full root
pytest suite and the documented Markdown lint gate as the offline tools permit. Compare failures with the base and record exact outcomes.

## Definition of Done

The generator, parity tests, and Markdown reference are committed locally. The untracked worker report names the commits and any verification the
orchestrator still needs to run.
