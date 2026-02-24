# Color schemes and graph attributes for architecture diagrams

GRAPH_ATTR = {
    "fontsize": "14",
    "bgcolor": "white",
    "pad": "0.5",
    "nodesep": "1.0",
    "ranksep": "1.5",
    "splines": "ortho",
    "compound": "true",
    "fontcolor": "#2D3436",
    "fontname": "Sans-Serif",
}

NODE_ATTR = {
    "fontsize": "13",
    "height": "1.4",
    "width": "1.4",
    "style": "rounded",
    "fixedsize": "true",
    "fontcolor": "#2D3436",
    "fontname": "Sans-Serif",
}

EDGE_ATTR = {
    "color": "#2D3436",
}

# Cluster background colors by tier
CLUSTER_COLORS = {
    "frontend":   {"bgcolor": "#E3F2FD"},  # Light Blue
    "backend":    {"bgcolor": "#E8F5E9"},  # Light Green
    "data":       {"bgcolor": "#FFF3E0"},  # Light Orange
    "security":   {"bgcolor": "#FCE4EC"},  # Light Pink
    "monitoring": {"bgcolor": "#F3E5F5"},  # Light Purple
    "network":    {"bgcolor": "#E0F7FA"},  # Light Cyan
    "loadbalancer": {"bgcolor": "#EDE7F6"}, # Light Indigo
    "default":    {"bgcolor": "#F5F5F5"},  # Light Gray
}

def cluster_attr(tier: str = "default", label_size: str = "13") -> dict:
    color = CLUSTER_COLORS.get(tier, CLUSTER_COLORS["default"])
    return {
        "fontsize": label_size,
        "bgcolor": color["bgcolor"],
        "style": "rounded",
        "margin": "15",
    }
