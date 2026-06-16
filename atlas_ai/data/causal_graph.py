"""
Causal graph data structures for representing AI evolution concepts and their relationships.
"""

from typing import List, Dict, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
import json


class EdgeType(str, Enum):
    """Types of causal relationships between AI concepts."""
    PREREQUISITE = "prerequisite"  # A is required before B
    ENABLES = "enables"  # A makes B possible
    REPLACES = "replaces"  # B supersedes A
    DERIVES_FROM = "derives_from"  # B is derived from A
    SOLVES = "solves"  # A solves problem B
    CREATES_PROBLEM = "creates_problem"  # A creates problem B


@dataclass
class CausalNode:
    """A single AI concept or paradigm shift in the ATLAS curriculum."""
    id: str
    name: str
    description: str
    category: str  # e.g., "mathematics", "neural_networks", "nlp", "agents"
    era: Optional[str] = None  # e.g., "1950-1980", "1980-2000"
    key_papers: List[str] = field(default_factory=list)
    key_researchers: List[str] = field(default_factory=list)
    prerequisites: List[str] = field(default_factory=list)  # IDs of prerequisite nodes
    impact_level: Optional[int] = None  # 1-5 scale
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "era": self.era,
            "key_papers": self.key_papers,
            "key_researchers": self.key_researchers,
            "prerequisites": self.prerequisites,
            "impact_level": self.impact_level,
        }


@dataclass
class CausalEdge:
    """A directed relationship between two AI concepts."""
    source_id: str
    target_id: str
    edge_type: EdgeType
    strength: float = 1.0  # 0.0-1.0, how strong the causal relationship is
    explanation: str = ""  # Why this relationship exists
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return {
            "source_id": self.source_id,
            "target_id": self.target_id,
            "edge_type": self.edge_type.value,
            "strength": self.strength,
            "explanation": self.explanation,
        }


class CausalGraph:
    """A directed acyclic graph representing causal relationships in AI evolution."""
    
    def __init__(self):
        """Initialize an empty causal graph."""
        self.nodes: Dict[str, CausalNode] = {}
        self.edges: List[CausalEdge] = []
        self._outgoing_edges: Dict[str, List[CausalEdge]] = {}
        self._incoming_edges: Dict[str, List[CausalEdge]] = {}
    
    def add_node(self, node: CausalNode) -> None:
        """Add a node to the graph."""
        self.nodes[node.id] = node
        if node.id not in self._outgoing_edges:
            self._outgoing_edges[node.id] = []
        if node.id not in self._incoming_edges:
            self._incoming_edges[node.id] = []
    
    def add_edge(self, edge: CausalEdge) -> None:
        """Add a directed edge to the graph."""
        if edge.source_id not in self.nodes or edge.target_id not in self.nodes:
            raise ValueError(
                f"Edge references non-existent nodes: "
                f"{edge.source_id} -> {edge.target_id}"
            )
        self.edges.append(edge)
        self._outgoing_edges[edge.source_id].append(edge)
        self._incoming_edges[edge.target_id].append(edge)
    
    def get_prerequisites(self, node_id: str) -> List[CausalNode]:
        """Get all prerequisite nodes (incoming PREREQUISITE edges)."""
        if node_id not in self.nodes:
            raise ValueError(f"Node {node_id} not found in graph")
        
        prereqs = []
        for edge in self._incoming_edges.get(node_id, []):
            if edge.edge_type == EdgeType.PREREQUISITE:
                prereqs.append(self.nodes[edge.source_id])
        return prereqs
    
    def get_enables(self, node_id: str) -> List[CausalNode]:
        """Get all concepts enabled by this node (outgoing ENABLES edges)."""
        if node_id not in self.nodes:
            raise ValueError(f"Node {node_id} not found in graph")
        
        enabled = []
        for edge in self._outgoing_edges.get(node_id, []):
            if edge.edge_type == EdgeType.ENABLES:
                enabled.append(self.nodes[edge.target_id])
        return enabled
    
    def get_causal_path(self, start_id: str, end_id: str) -> Optional[List[str]]:
        """Find a causal path from start_id to end_id using BFS."""
        if start_id not in self.nodes or end_id not in self.nodes:
            return None
        
        from collections import deque
        queue = deque([(start_id, [start_id])])
        visited = {start_id}
        
        while queue:
            current, path = queue.popleft()
            
            if current == end_id:
                return path
            
            for edge in self._outgoing_edges.get(current, []):
                target = edge.target_id
                if target not in visited:
                    visited.add(target)
                    queue.append((target, path + [target]))
        
        return None
    
    def get_all_prerequisites_transitive(self, node_id: str) -> Set[str]:
        """Get all prerequisite nodes transitively (including indirect prerequisites)."""
        if node_id not in self.nodes:
            raise ValueError(f"Node {node_id} not found in graph")
        
        visited = set()
        to_visit = [node_id]
        
        while to_visit:
            current = to_visit.pop()
            if current in visited:
                continue
            visited.add(current)
            
            for edge in self._incoming_edges.get(current, []):
                if edge.edge_type == EdgeType.PREREQUISITE:
                    if edge.source_id not in visited:
                        to_visit.append(edge.source_id)
        
        visited.discard(node_id)  # Remove the node itself
        return visited
    
    def to_dict(self) -> Dict:
        """Convert the entire graph to a dictionary for serialization."""
        return {
            "nodes": {node_id: node.to_dict() for node_id, node in self.nodes.items()},
            "edges": [edge.to_dict() for edge in self.edges],
        }
    
    def to_json(self, filepath: str) -> None:
        """Save the graph to a JSON file."""
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    @classmethod
    def from_json(cls, filepath: str) -> "CausalGraph":
        """Load a graph from a JSON file."""
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        graph = cls()
        
        # Add all nodes
        for node_id, node_data in data.get("nodes", {}).items():
            node = CausalNode(**node_data)
            graph.add_node(node)
        
        # Add all edges
        for edge_data in data.get("edges", []):
            edge_type = EdgeType(edge_data["edge_type"])
            edge = CausalEdge(
                source_id=edge_data["source_id"],
                target_id=edge_data["target_id"],
                edge_type=edge_type,
                strength=edge_data.get("strength", 1.0),
                explanation=edge_data.get("explanation", ""),
            )
            graph.add_edge(edge)
        
        return graph
    
    def summary(self) -> str:
        """Return a summary of the graph."""
        return (
            f"CausalGraph(nodes={len(self.nodes)}, edges={len(self.edges)}, "
            f"categories={len(set(n.category for n in self.nodes.values()))})"
        )
