"""Reusable Plotly figure builders for the Public Transport Performance Dashboard."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

PALETTE = {
    "navy": "#0F172A",
    "slate": "#334155",
    "muted": "#64748B",
    "grid": "#EEF2F6",
    "blue": "#3B5BDB",
    "teal": "#0D9488",
    "amber": "#F59E0B",
    "red": "#E11D48",
    "bg": "#FFFFFF",
}

VEHICLE_COLORS = {"Bus": PALETTE["blue"], "Minibus": PALETTE["amber"]}
ONTIME_COLORS = {"Yes": PALETTE["teal"], "No": PALETTE["red"]}
ROUTE_ORDER = ["Route 1", "Route 2", "Route 3", "Route 4", "Route 5"]


def _apply_base_layout(fig: go.Figure, title: str, height: int = 360) -> go.Figure:
    """Apply consistent typography, margins, and grid styling to any chart."""
    fig.update_layout(
        title={
            "text": title,
            "x": 0.0,
            "y": 0.96,
            "xanchor": "left",
            "yanchor": "top",
            "font": {
                "size": 15,
                "color": PALETTE["navy"],
                "family": "Inter, Segoe UI, -apple-system, sans-serif",
            },
        },
        height=height,
        margin={"l": 52, "r": 20, "t": 78, "b": 44},
        paper_bgcolor=PALETTE["bg"],
        plot_bgcolor=PALETTE["bg"],
        font={"family": "Inter, Segoe UI, -apple-system, sans-serif", "size": 12, "color": PALETTE["slate"]},
        hoverlabel={
            "bgcolor": "#111827",
            "bordercolor": "#111827",
            "font_color": "#FFFFFF",
            "font_size": 12,
        },
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "left",
            "x": 0.0,
            "title_text": "",
            "font": {"size": 11, "color": PALETTE["muted"]},
        },
    )
    fig.update_xaxes(showgrid=False, linecolor="#E5E7EB", tickfont={"size": 11, "color": PALETTE["muted"]})
    fig.update_yaxes(
        gridcolor=PALETTE["grid"],
        gridwidth=1,
        griddash="dot",
        zeroline=False,
        linecolor="#E5E7EB",
        tickfont={"size": 11, "color": PALETTE["muted"]},
    )
    return fig


def build_empty_figure(title: str, message: str = "No trips match the selected filters.") -> go.Figure:
    """Create a clean empty-state figure when no records match active filters."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        font={"size": 13, "color": PALETTE["muted"]},
    )
    fig = _apply_base_layout(fig, title)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return fig


def create_passengers_by_route_chart(df: pd.DataFrame) -> go.Figure:
    """Create a horizontal bar chart of total passengers and average load by route."""
    title = "Total Passengers & Average Load by Route"
    if df.empty:
        return build_empty_figure(title)

    grouped = (
        df.groupby("Route", as_index=False)
        .agg(
            Total_Passengers=("Passengers", "sum"),
            Avg_Passengers=("Passengers", "mean"),
            Trips=("Trip_ID", "count"),
            Total_Revenue=("Fare_Revenue_ETB", "sum"),
        )
        .sort_values("Total_Passengers", ascending=True)
    )

    fig = go.Figure(
        go.Bar(
            x=grouped["Total_Passengers"],
            y=grouped["Route"],
            orientation="h",
            marker={"color": PALETTE["blue"], "cornerradius": 6},
            text=[
                f"{int(pax):,} pax ({avg:.1f}/trip)"
                for pax, avg in zip(grouped["Total_Passengers"], grouped["Avg_Passengers"])
            ],
            textposition="auto",
            cliponaxis=False,
            customdata=grouped[["Trips", "Avg_Passengers", "Total_Revenue"]],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Total Passengers: %{x:,}<br>"
                "Trips: %{customdata[0]}<br>"
                "Avg Passengers/Trip: %{customdata[1]:.1f}<br>"
                "Fare Revenue: %{customdata[2]:,} ETB"
                "<extra></extra>"
            ),
        )
    )
    max_pax = float(grouped["Total_Passengers"].max()) if not grouped.empty else 100.0
    fig = _apply_base_layout(fig, title)
    fig.update_xaxes(
        title_text="Total Passengers (count)",
        range=[0, max_pax * 1.18],
        showgrid=True,
        gridcolor=PALETTE["grid"],
    )
    fig.update_yaxes(title_text="", showgrid=False)
    return fig


def create_duration_by_route_chart(df: pd.DataFrame) -> go.Figure:
    """Create a box plot comparing trip duration distributions across routes."""
    title = "Trip Duration Distribution by Route (Minutes)"
    if df.empty:
        return build_empty_figure(title)

    present_routes = [r for r in ROUTE_ORDER if r in df["Route"].unique()]
    extra_routes = sorted(set(df["Route"].unique()) - set(present_routes))
    ordered_routes = present_routes + extra_routes

    fig = px.box(
        df,
        x="Route",
        y="Trip_Duration_Min",
        category_orders={"Route": ordered_routes},
        points="all",
        hover_data=["Trip_ID", "Vehicle_Type", "Peak_Period", "On_Time"],
        color_discrete_sequence=[PALETTE["teal"]],
    )
    fig.update_traces(
        boxmean=True,
        marker={"size": 5, "opacity": 0.55},
        line={"width": 1.8},
    )
    fig = _apply_base_layout(fig, title)
    fig.update_xaxes(title_text="Route")
    fig.update_yaxes(title_text="Trip Duration (min)")
    return fig


def create_ontime_comparison_chart(df: pd.DataFrame, group_by: str = "Route") -> go.Figure:
    """Create a stacked bar chart of On-Time vs Delayed trips by selected dimension."""
    valid_dims = {
        "Route": "Route",
        "Peak_Period": "Peak Period",
        "Vehicle_Type": "Vehicle Type",
    }
    col = group_by if group_by in valid_dims else "Route"
    dim_label = valid_dims[col]
    title = f"On-Time vs. Delayed Trips by {dim_label}"
    if df.empty:
        return build_empty_figure(title)

    summary = (
        df.groupby([col, "On_Time"], as_index=False)
        .agg(Trips=("Trip_ID", "count"))
    )
    totals = summary.groupby(col)["Trips"].transform("sum")
    summary["Pct"] = (summary["Trips"] / totals * 100).round(1)

    if col == "Route":
        order = [r for r in ROUTE_ORDER if r in summary[col].unique()]
    else:
        order = sorted(summary[col].unique())

    fig = go.Figure()
    for status, label, color in [
        ("Yes", "On-Time (Yes)", ONTIME_COLORS["Yes"]),
        ("No", "Delayed (No)", ONTIME_COLORS["No"]),
    ]:
        sub = (
            summary[summary["On_Time"] == status]
            .set_index(col)[["Trips", "Pct"]]
            .reindex(order)
            .fillna(0.0)
        )
        fig.add_trace(
            go.Bar(
                name=label,
                x=order,
                y=sub["Trips"].astype(int),
                marker={"color": color, "cornerradius": 6},
                text=[
                    f"{int(t)} ({p:.0f}%)" if t > 0 else ""
                    for t, p in zip(sub["Trips"], sub["Pct"])
                ],
                textposition="inside",
                customdata=sub["Pct"],
                hovertemplate=(
                    f"<b>%{{x}}</b> — {label}<br>"
                    "Trips: %{y}<br>"
                    "Share: %{customdata:.1f}%"
                    "<extra></extra>"
                ),
            )
        )

    fig.update_layout(barmode="stack")
    fig = _apply_base_layout(fig, title)
    fig.update_xaxes(title_text=dim_label)
    fig.update_yaxes(title_text="Number of Trips")
    return fig


def create_monthly_trend_chart(df: pd.DataFrame) -> go.Figure:
    """Create a dual-axis trend chart of monthly fare revenue and on-time rate."""
    title = "Monthly Fare Revenue & On-Time Reliability Trend"
    if df.empty:
        return build_empty_figure(title)

    monthly = (
        df.groupby(["Month", "Month_Label"], as_index=False)
        .agg(
            Total_Revenue=("Fare_Revenue_ETB", "sum"),
            Total_Passengers=("Passengers", "sum"),
            Trips=("Trip_ID", "count"),
            On_Time_Rate=("On_Time_Flag", lambda s: round(float(s.mean()) * 100, 1)),
        )
        .sort_values("Month")
    )

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(
            name="Fare Revenue (ETB)",
            x=monthly["Month_Label"],
            y=monthly["Total_Revenue"],
            marker={"color": "rgba(59, 91, 219, 0.85)", "cornerradius": 6},
            customdata=monthly[["Trips", "Total_Passengers"]],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Fare Revenue: %{y:,} ETB<br>"
                "Trips: %{customdata[0]}<br>"
                "Passengers: %{customdata[1]:,}"
                "<extra></extra>"
            ),
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            name="On-Time Rate (%)",
            x=monthly["Month_Label"],
            y=monthly["On_Time_Rate"],
            mode="lines+markers+text",
            text=[f"{val:.0f}%" for val in monthly["On_Time_Rate"]],
            textposition="top center",
            line={"color": PALETTE["amber"], "width": 3, "shape": "spline"},
            marker={"size": 8, "color": PALETTE["amber"], "line": {"width": 2, "color": "#FFFFFF"}},
            hovertemplate="<b>%{x}</b><br>On-Time Rate: %{y:.1f}%<extra></extra>",
        ),
        secondary_y=True,
    )

    fig = _apply_base_layout(fig, title)
    fig.update_layout(margin={"l": 56, "r": 56, "t": 78, "b": 44})
    fig.update_xaxes(title_text="Month (2025)")
    fig.update_yaxes(title_text="Fare Revenue (ETB)", secondary_y=False)
    fig.update_yaxes(
        title_text="On-Time Rate (%)",
        range=[0, 120],
        showgrid=False,
        secondary_y=True,
    )
    return fig


def create_passengers_vs_revenue_scatter(df: pd.DataFrame) -> go.Figure:
    """Create a scatter plot of Passengers vs Fare Revenue colored by Vehicle Type."""
    title = "Passengers vs. Fare Revenue by Vehicle Type"
    if df.empty:
        return build_empty_figure(title)

    fig = px.scatter(
        df,
        x="Passengers",
        y="Fare_Revenue_ETB",
        color="Vehicle_Type",
        symbol="On_Time",
        color_discrete_map=VEHICLE_COLORS,
        hover_data={
            "Trip_ID": True,
            "Route": True,
            "Peak_Period": True,
            "Trip_Duration_Min": True,
            "Fuel_Used_L": True,
            "Fare_Per_Passenger_ETB": True,
        },
    )
    fig.update_traces(marker={"size": 9, "opacity": 0.85, "line": {"width": 0.8, "color": "#FFFFFF"}})
    fig = _apply_base_layout(fig, title)
    fig.update_xaxes(title_text="Passengers per Trip (count)", showgrid=True, gridcolor=PALETTE["grid"])
    fig.update_yaxes(title_text="Fare Revenue (ETB)")
    return fig


def create_revenue_share_pie_chart(df: pd.DataFrame, group_by: str = "Route") -> go.Figure:
    """Create a donut pie chart showing fare revenue share across the selected dimension."""
    valid_dims = {
        "Route": "Route",
        "Vehicle_Type": "Vehicle Type",
        "Peak_Period": "Peak Period",
    }
    col = group_by if group_by in valid_dims else "Route"
    dim_label = valid_dims[col]
    title = f"Fare Revenue Share by {dim_label}"
    if df.empty:
        return build_empty_figure(title)

    grouped = (
        df.groupby(col, as_index=False)
        .agg(
            Total_Revenue=("Fare_Revenue_ETB", "sum"),
            Trips=("Trip_ID", "count"),
            Total_Passengers=("Passengers", "sum"),
        )
    )
    if col == "Route":
        order = [r for r in ROUTE_ORDER if r in grouped[col].unique()]
        grouped[col] = pd.Categorical(grouped[col], categories=order, ordered=True)
        grouped = grouped.sort_values(col)
    else:
        grouped = grouped.sort_values("Total_Revenue", ascending=False)

    color_map = {
        "Bus": PALETTE["blue"],
        "Minibus": PALETTE["amber"],
        "Peak": PALETTE["blue"],
        "Off-peak": PALETTE["teal"],
    }
    route_colors = [PALETTE["blue"], PALETTE["teal"], PALETTE["amber"], "#6366F1", PALETTE["muted"]]
    if col == "Route":
        slice_colors = [route_colors[i % len(route_colors)] for i in range(len(grouped))]
    else:
        slice_colors = [color_map.get(str(val), PALETTE["blue"]) for val in grouped[col]]

    total_rev = int(grouped["Total_Revenue"].sum())
    fig = go.Figure(
        go.Pie(
            labels=grouped[col].astype(str),
            values=grouped["Total_Revenue"],
            hole=0.56,
            sort=False,
            domain={"x": [0.0, 0.70], "y": [0.06, 0.94]},
            marker={"colors": slice_colors, "line": {"color": "#FFFFFF", "width": 2.5}},
            textinfo="percent",
            textposition="inside",
            insidetextfont={"color": "#FFFFFF", "size": 11.5},
            customdata=grouped[["Trips", "Total_Passengers"]],
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Fare Revenue: %{value:,} ETB (%{percent})<br>"
                "Trips: %{customdata[0]}<br>"
                "Passengers: %{customdata[1]:,}"
                "<extra></extra>"
            ),
        )
    )

    fig = _apply_base_layout(fig, title)
    fig.update_layout(
        margin={"l": 20, "r": 20, "t": 68, "b": 20},
        legend={
            "orientation": "v",
            "x": 0.75,
            "xanchor": "left",
            "y": 0.5,
            "yanchor": "middle",
            "font": {"size": 12, "color": PALETTE["slate"]},
        },
        annotations=[
            {
                "text": f"<b>{total_rev:,}</b><br><span style='font-size:11px;color:#64748B'>Total ETB</span>",
                "x": 0.35,
                "y": 0.50,
                "xref": "paper",
                "yref": "paper",
                "showarrow": False,
                "font": {"size": 15, "color": PALETTE["navy"]},
                "align": "center",
            }
        ],
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return fig
