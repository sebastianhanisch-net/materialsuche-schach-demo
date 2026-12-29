"""Diagramme (Achsen gesperrt)."""

from __future__ import annotations

import plotly.graph_objects as go

BESTE = "#1f6fb2"
ANDERE = "#b9c2cf"
MINIMAX = "#c0392b"


def erste_zuege_balken(zeilen: list[dict]) -> go.Figure:
    """`zeilen`: {"zug", "wert" (Bauerneinheiten, Matt gekappt), "text", "bester"}."""
    fig = go.Figure(go.Bar(
        x=[z["zug"] for z in zeilen], y=[z["wert"] for z in zeilen],
        marker_color=[BESTE if z["bester"] else ANDERE for z in zeilen],
        customdata=[z["text"] for z in zeilen], hovertemplate="%{x}: %{customdata}<extra></extra>",
    ))
    fig.update_layout(height=300, margin=dict(l=8, r=8, t=8, b=8), showlegend=False, separators=",.")
    fig.update_xaxes(title="erster Zug", fixedrange=True, type="category", tickangle=-60)
    fig.update_yaxes(title="Wert in Bauern", fixedrange=True, zeroline=True, zerolinecolor="#777777")
    return fig


def knoten_linien(tiefen: list[int], alpha_beta: list[int], minimax: list[int | None]) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=tiefen, y=alpha_beta, mode="lines+markers", name="Alpha-Beta", line=dict(color=BESTE)))
    fig.add_trace(go.Scatter(x=[t for t, m in zip(tiefen, minimax) if m is not None], y=[m for m in minimax if m is not None],
                             mode="lines+markers", name="volles Minimax", line=dict(color=MINIMAX)))
    fig.update_layout(height=300, margin=dict(l=8, r=8, t=8, b=8), separators=",.", legend=dict(orientation="h", y=1.15))
    fig.update_xaxes(title="Tiefe", fixedrange=True, dtick=1)
    fig.update_yaxes(title="Knoten (Zehnerschritte)", fixedrange=True, type="log", dtick=1)
    return fig
