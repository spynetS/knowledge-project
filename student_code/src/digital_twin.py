"""Implement your RDF digital twin here."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

import json

from rdflib import Graph, Namespace, RDF, Literal

from student_code.provided.kg_to_asp import asp_name, graph_to_asp
from student_code.provided.owl_reasoner import run_owl_reasoner

EX = Namespace("https://example.org/krr-manufacturing#")


class DigitalTwin:
    def __init__(self, ontology_path: Path) -> None:
        self.ontology_path = ontology_path
        # This graph is the semantic view used by queries and ASP export.
        self.graph = Graph()
        self.observation_counter = 0
        # Map normalized ASP names back to exact simulator IDs (e.g. joba1 -> JobA1).
        self.entity_names: dict[str, str] = {}

    def update(self, snapshot: dict[str, Any], observations: Iterable[dict[str, Any]]) -> None:
        """Update the RDF graph from the latest simulator state.

        TODO Task 3:
        - rebuild the graph from the ontology and current asserted facts; +
        - preserve observation history if desired; - 
        - represent current machine states without retaining stale states; +
        - represent products and production jobs; +
        - translate sensor observations into RDF individuals; + 
        - invoke self.reason() after the explicit graph is complete. +
        """
        self.graph = Graph()
        self.graph.parse(self.ontology_path, format="turtle")

        # Updating machines
        for key in snapshot['machines']:
            value = snapshot['machines'][key]
            m = EX[value["id"]]
            self.remember(value["id"])
            # its already defined as type machine in ontology

            print("setting sensor", value['sensor'])
            self.graph.add((m, EX.hasSensor, EX[value['sensor']]))
            print("setting state", value['state'])
            self.graph.add((m, EX.hasState, Literal(value['state'])))

            # skipping workstation and type because they are set in the ontology
            if value['job']:
                print("setting job", value['job'])
                self.graph.add((m, EX.currentJob, EX[value['job']]))
                
        for key in snapshot['products']:
            value = snapshot['products'][key]
            m = EX[value['id']]
            self.remember(value["id"])
            self.graph.add((m, RDF.type, EX[value["product_type"]]))
            
        for key in snapshot['jobs']:
            value = snapshot['jobs'][key]
            m = EX[value['id']]
            self.remember(m)
            self.graph.add((m, RDF.type, EX.ProductionJob))
            self.graph.add((m, EX.producesProduct, EX[value['product']]))
            self.graph.add((m, EX.hasJobState, Literal(value['state'])))
            self.graph.add((m, EX.nextOperation, EX[value['next_operation']]))

            for op in value['completed_operations']:
                self.graph.add((m, EX.completedOperation, EX[value['completed_operation']]))



            if value["assigned_machine"]:
                self.graph.add((m, EX.assignedTo, EX[value['assigned_machine']]))
            

        for ob in observations:
            if ob["type"] != "SensorObservation":
                continue
            id = f"SensorObservation-{ob['tick']}-{ob['sensor']}"
            sb = EX[id]
            self.observation_counter += 1
            self.remember(id)

            self.graph.add((sb, EX.observedAt, Literal(ob['tick'])))
            self.graph.add((sb, EX.observedBy, EX[ob['sensor']]))
            self.graph.add((sb, EX.observes, EX[ob['observes']]))
            self.graph.add((sb, EX.observedProperty, Literal(ob['property'])))
            self.graph.add((sb, EX.observedValue, Literal(ob['value'])))

        self.reason()

    def reason(self) -> None:
        """Materialize OWL 2 RL over the current asserted graph."""
        self.graph = run_owl_reasoner(self.graph)

    def query_file(self, path: Path) -> list[dict[str, str]]:
        """Provided SPARQL execution helper."""
        # SELECT bindings become dictionaries keyed by SPARQL variable name.
        # Values are strings for display; datatype information is not retained here.
        rows = self.graph.query(path.read_text(encoding="utf-8"))
        return [{str(key): str(value) for key, value in row.asdict().items()} for row in rows]

    def to_asp(self) -> str:
        """Use the KG-to-ASP adapter you complete."""
        return graph_to_asp(self.graph)

    def remember(self, identifier: str) -> None:
        """Register simulator IDs while you represent their entities in RDF."""
        self.entity_names[asp_name(identifier)] = identifier

    def simulator_name(self, identifier: str) -> str:
        """Resolve an ASP name for an action; register job IDs with remember()."""
        return self.entity_names.get(identifier, identifier.upper() if identifier.startswith("m") else identifier)
