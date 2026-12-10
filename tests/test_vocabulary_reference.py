import os
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
GENERATOR = REPO_ROOT / "scripts" / "build_vocabulary.py"
CANONICAL_TURTLE = REPO_ROOT / "sources" / "ontology-semantic-canon.ttl"


def generate(source, destination, seed):
    result = subprocess.run(
        [
            sys.executable, str(GENERATOR), "--source", str(source),
            "--output", str(destination / "vocabulary.md"),
        ],
        cwd=destination.parent,
        env={**os.environ, "PYTHONHASHSEED": str(seed)},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    return {
        path.relative_to(destination).as_posix(): path.read_bytes()
        for path in destination.rglob("*.md")
    }


def test_multilingual_fixture_has_stable_labels_and_references(tmp_path):
    prefixes = """\
@prefix ex: <https://example.test/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
"""
    triples = """\
ex:alpha a owl:Class .
ex:alpha rdfs:label "Zeta"@en .
ex:alpha rdfs:label "Alpha"@en .
ex:alpha rdfs:label "British"@en-GB .
ex:alpha rdfs:label "Plain" .
ex:alpha rdfs:label "Définition"@fr .
ex:alpha skos:altLabel "Alias"@fr .
ex:alpha skos:definition "Ground definition"@en .
ex:alpha skos:definition "Autre définition"@fr .
ex:alpha skos:definition <https://example.test/definition> .
ex:alpha rdfs:comment "Secondary note" .
ex:beta a owl:Class ; rdfs:label "Alpha"@en .
ex:uk a owl:Class ; rdfs:label "UK label"@en-GB, "Plain UK" .
ex:plain a owl:Class ; rdfs:label "Plain label", "Français"@fr .
ex:foreign a owl:Class ; skos:prefLabel "Zweit"@de, "Début"@fr .
ex:unlabeled a owl:Class .
ex:instance a owl:NamedIndividual ; rdfs:label "Outside scope" .
[] a owl:Class .
ex:relation a owl:ObjectProperty, owl:AnnotationProperty .
ex:relation rdfs:label "Relates *things*" .
ex:relation rdfs:comment "Fallback definition" .
ex:relation rdfs:domain ex:unlabeled, ex:alpha, [ a owl:Class ] .
ex:relation rdfs:range xsd:string, ex:beta .
ex:value a owl:DatatypeProperty .
""".splitlines()
    first_source = tmp_path / "first.ttl"
    second_source = tmp_path / "second.ttl"
    first_source.write_text(prefixes + "\n".join(triples) + "\n", encoding="utf-8")
    second_source.write_text(prefixes + "\n".join(reversed(triples)) + "\n", encoding="utf-8")

    pages = generate(first_source, tmp_path / "first", seed=1)
    assert pages == generate(second_source, tmp_path / "second", seed=2)
    index = pages["vocabulary.md"].decode("utf-8")
    assert "6 classes" in index
    assert "2 properties" in index
    classes = pages["vocabulary/classes-001.md"].decode("utf-8")
    properties = pages["vocabulary/properties-001.md"].decode("utf-8")
    assert classes.count("\n## Alpha\n") == 2
    assert classes.index("`https://example.test/alpha`") < classes.index("`https://example.test/beta`")
    assert classes.index("Zeta") < classes.index("British") < classes.index("Plain") < classes.index("Alias")
    assert "Définition" in classes
    assert "## UK label\n" in classes
    assert "## Plain label\n" in classes
    assert "## Zweit\n" in classes
    assert "`https://example.test/unlabeled`" in classes
    assert "Ground definition" in classes
    assert "Autre définition" in classes
    assert "`https://example.test/definition`" in classes
    assert "Secondary note" not in classes
    assert "Outside scope" not in classes
    _, relation = properties.split(r"## Relates \*things\*", 1)
    assert properties.count("`https://example.test/relation`") == 1
    assert "Object property, Annotation property" in relation
    assert "Datatype property" in properties
    assert "Fallback definition" in relation
    domain, ranges = relation.split("**Domain**", 1)[1].split("**Range**", 1)
    assert domain.index("`https://example.test/alpha`") < domain.index("`https://example.test/unlabeled`")
    assert "Anonymous OWL expression" in domain
    assert ranges.index("`http://www.w3.org/2001/XMLSchema#string`") < ranges.index("`https://example.test/beta`")
    assert "**Domain** Unspecified" in properties
    assert "**Range** Unspecified" in properties


def test_canonical_turtle_is_byte_reproducible(tmp_path):
    pages = generate(CANONICAL_TURTLE, tmp_path / "first", seed=1)
    assert pages == generate(CANONICAL_TURTLE, tmp_path / "second", seed=2)
    index = pages["vocabulary.md"]
    detail_pages = {name: content for name, content in pages.items() if name != "vocabulary.md"}
    assert len(detail_pages) > 2
    assert all(f"]({name})".encode() in index for name in detail_pages)
    assert all(len(content) <= 320_000 for content in detail_pages.values())
    assert any(b"`https://ontology.catholicos.catholic/RLdgWVNya1F84PAUEqTftE`" in page for page in detail_pages.values())
    assert any(b"`http://purl.org/dc/elements/1.1/source`" in page for page in detail_pages.values())
