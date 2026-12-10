from pathlib import Path

import pytest
from rdflib import Graph, Namespace

REPO_ROOT = Path(__file__).resolve().parents[1]
QUERY_DIR = REPO_ROOT / "queries" / "rdflib"
OSC = Namespace("https://ontology.catholicos.catholic/")

EXPECTED_ROWS = {
    "01-church-hierarchy.rq": {
        (OSC.RLdgWVNya1F84PAUEqTftE, "Bishop", "Clergy"),
        (OSC.RBXHaUVEDx0cHcNVROgNMhj, "Pope", "Bishop"),
    },
    "02-consecrated-life.rq": {
        (OSC.R82G7cJIoozrHVO1hXAdPAq, "Religious Brother", "Male Religious"),
        (OSC.RB3vzN2EDHRDJEMb4GfqXwR, "Religious Sister", "Female Religious"),
    },
    "03-sacraments.rq": {
        (OSC.R8IG2xzz6DkWBumc1ZiMyx9, "Sacraments of Initiation", "Sacraments"),
    },
    "04-liturgy.rq": {
        (OSC.R8LJ1TndQGbjijPlCsU5DnP, "Mass", "Liturgy"),
    },
    "05-canon-law.rq": {
        (OSC.RDCWfUYXx114d8AdyJQmbzH, "Canon Law System", "Religious Law System"),
    },
    "06-religious-events.rq": {
        (OSC.RB91Ir5bSOsoHyaGccORDpQ, "Sacraments", "Religious Events"),
        (OSC.RDiYA0x2kAubW5cDdOR4oZV, "Liturgy", "Religious Events"),
    },
    "07-disambiguation.rq": {
        (OSC.R7Npz2dMwAvM2YkbcTKhvKy, "Primary Canon", "Document Types"),
        (OSC.RDCWfUYXx114d8AdyJQmbzH, "Canon Law System", "Religious Law System"),
    },
    "08-hierarchy-tree.rq": {
        (OSC.RLdgWVNya1F84PAUEqTftE, "Bishop", "Clergy"),
        (OSC.R8IG2xzz6DkWBumc1ZiMyx9, "Sacraments of Initiation", "Sacraments"),
        (OSC.R8Gd7WwiPcsS27EhelU1Y47, "Male Religious", "Consecrated Persons"),
    },
}


@pytest.fixture(scope="module")
def canon_graph():
    return Graph().parse(
        REPO_ROOT / "sources" / "ontology-semantic-canon.ttl", format="turtle"
    )


@pytest.mark.parametrize("query_name", EXPECTED_ROWS)
def test_semantic_query_contract(canon_graph, query_name):
    result = canon_graph.query((QUERY_DIR / query_name).read_text(encoding="utf-8"))

    expected_variables = {"class", "label", "parentLabel"}
    if query_name != "08-hierarchy-tree.rq":
        expected_variables.add("definition")
    assert {str(variable) for variable in result.vars} == expected_variables

    actual_rows = {
        (row["class"], str(row.label), str(row.parentLabel)) for row in result
    }
    assert EXPECTED_ROWS[query_name] <= actual_rows
