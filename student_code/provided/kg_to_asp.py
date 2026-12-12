"""Partial RDF-to-ASP adapter provided as a starting point.

Complete this file to match your ontology and ASP design.
Only capability export is demonstrated; you may modify that example too.

The vocabulary and input fact predicates below are defaults, not requirements.

Keep the mappings consistent with the ontology, ASP rules, and identifier mapping used to translate decisions back to simulator entities. The provided action adapter expects ASP decisions in the form assign(Job,Machine).
"""

from __future__ import annotations

import re
from typing import Any

from rdflib import Graph, Namespace, RDF

EX = Namespace("https://example.org/krr-manufacturing#")


def asp_name(value: str) -> str:
    """Normalize an identifier to an ASP constant; keep entity names unique."""
    name = re.sub(r"[^a-zA-Z0-9_]", "_", value).lower()
    return name if not name[:1].isdigit() else f"id_{name}"


def local_name(resource: Any) -> str:
    # Default ontology IRIs use fragment names, such as ...#M1.
    # Adapt this extraction if your ontology uses another IRI structure.
    return str(resource).rsplit("#", 1)[-1]


def graph_to_asp(graph: Graph) -> str:
    """Export example capability facts; complete the remaining mappings."""
    facts: set[str] = set()
    # Example: export capability links from the OWL-expanded graph.
    # Adapt the namespace, property, and ASP predicate to your own design.
    for machine, operation in graph.subject_objects(EX.canPerformOperation):
        machine_name = asp_name(local_name(machine))
        operation_name = asp_name(local_name(operation))
        facts.add(f"capable({machine_name},{operation_name}).")
    
    for machine in graph.subjects(RDF.type, EX.Machine):
        machine_name = asp_name(local_name(machine))
        facts.add(f"machine({machine_name}).")

    for machine, literal in graph.subject_objects(EX.hasState):
        machine_name = asp_name(local_name(machine))
        literal_name = asp_name(str(literal))
        facts.add(f"machine_state({machine_name},{literal_name}).")
    
    for job in graph.subjects(RDF.type, EX.ProductionJob):
        job_name = asp_name(local_name(job))
        facts.add(f"job({job_name}).")

    for job, state in graph.subject_objects(EX.hasJobState):
        job_name = asp_name(local_name(job))
        state_name = asp_name(local_name(state))
        facts.add(f"job_state({job_name},{state_name}).")
    
    for job, operation in graph.subject_objects(EX.nextOperation):
        job_name = asp_name(local_name(job))
        operation_name = asp_name(local_name(operation))
        facts.add(f"next_op({job_name},{operation_name}).")

    for job, operation in graph.subject_objects(EX.completedOperation):
        job_name = asp_name(local_name(job))
        operation_name = asp_name(local_name(operation))
        facts.add(f"completed_op({job_name},{operation_name}).")

    return "\n".join(sorted(facts)) + "\n"
