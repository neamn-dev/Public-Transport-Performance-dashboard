"""Reusable Dash UI components for the Public Transport Performance Dashboard."""

from __future__ import annotations

from typing import Any

import dash_bootstrap_components as dbc
from dash import dash_table, dcc, html
import pandas as pd


def build_kpi_card(
    title: str,
    value_id: str,
    subtext_id: str,
    accent_color: str,
    badge_text: str,
    icon_name: str = "chart",
    is_hero: bool = False,
) -> dbc.Col:
    """Create a structured, responsive KPI summary card matching the template layout."""
    card_class = "kpi-card kpi-card--hero" if is_hero else "kpi-card"
    icon_style = {} if is_hero else {"color": accent_color}

    return dbc.Col(
        html.Div(
            className=card_class,
            children=[
                html.Div(
                    className="kpi-card-top",
                    children=[
                        html.Div(
                            className="kpi-icon-box",
                            style=icon_style,
                            children=[html.Span(className=f"ui-icon ui-icon-{icon_name}")],
                        ),
                        html.Span(badge_text, className="kpi-badge"),
                    ],
                ),
                html.Div(title, className="kpi-title"),
                html.Div(id=value_id, className="kpi-value"),
                html.Div(id=subtext_id, className="kpi-subtext"),
            ],
        ),
        xs=12,
        sm=6,
        lg=3,
        className="mb-3",
    )


def _build_filter_block(
    label: str,
    dropdown_id: str,
    select_all_id: str,
    options: list[str],
) -> html.Div:
    """Create a labeled multi-select filter with a quick Select All action."""
    return html.Div(
        className="filter-group",
        children=[
            html.Div(
                className="filter-label-row",
                children=[
                    html.Label(label, className="filter-label"),
                    dbc.Button(
                        "Select All",
                        id=select_all_id,
                        color="link",
                        size="sm",
                        className="select-all-btn",
                        n_clicks=0,
                    ),
                ],
            ),
            dcc.Dropdown(
                id=dropdown_id,
                options=[{"label": opt, "value": opt} for opt in options],
                value=options,
                multi=True,
                placeholder=f"Select {label.lower()}...",
                clearable=True,
                className="filter-dropdown",
            ),
        ],
    )


def build_sidebar(df: pd.DataFrame) -> html.Aside:
    """Build the dashboard control sidebar containing filters and export tools."""
    routes = sorted(df["Route"].unique().tolist())
    vehicle_types = sorted(df["Vehicle_Type"].unique().tolist())
    peak_periods = sorted(df["Peak_Period"].unique().tolist())
    on_time_statuses = ["Yes", "No"]
    min_date = df["Date"].min().date()
    max_date = df["Date"].max().date()

    return html.Aside(
        className="sidebar",
        children=[
            html.Div(
                className="sidebar-brand",
                children=[
                    html.Span("GROUP 3 · TRANSIT ANALYTICS", className="brand-kicker"),
                    html.H2("Control Panel", className="brand-title"),
                    html.P(
                        "Filter trips across routes, fleet types, peak periods, and dates.",
                        className="brand-subtitle",
                    ),
                ],
            ),
            html.Div(id="filter-scope-pill", className="scope-pill"),
            html.Div(
                className="filter-group",
                children=[
                    html.Label("Date Range", className="filter-label"),
                    dcc.DatePickerRange(
                        id="filter-date-range",
                        min_date_allowed=min_date,
                        max_date_allowed=max_date,
                        start_date=min_date,
                        end_date=max_date,
                        display_format="YYYY-MM-DD",
                        className="date-picker-range",
                    ),
                ],
            ),
            _build_filter_block("Route", "filter-route", "btn-all-routes", routes),
            _build_filter_block(
                "Vehicle Type", "filter-vehicle", "btn-all-vehicles", vehicle_types
            ),
            _build_filter_block(
                "Peak Period", "filter-peak", "btn-all-peaks", peak_periods
            ),
            _build_filter_block(
                "On-Time Status", "filter-ontime", "btn-all-ontime", on_time_statuses
            ),
            dbc.Button(
                "Reset All Filters",
                id="btn-reset-filters",
                color="secondary",
                outline=True,
                className="w-100 reset-btn mt-2",
                n_clicks=0,
            ),
            html.Hr(className="sidebar-divider"),
            html.Div(
                className="export-section",
                children=[
                    html.Label("Export Data", className="filter-label"),
                    dbc.Button(
                        "Download Filtered Data (.xlsx)",
                        id="btn-download-filtered",
                        color="primary",
                        className="w-100 export-btn mb-2",
                        n_clicks=0,
                    ),
                    dbc.Button(
                        "Download Cleaned Dataset (.xlsx)",
                        id="btn-download-cleaned",
                        color="light",
                        outline=True,
                        className="w-100 export-btn",
                        n_clicks=0,
                    ),
                    dcc.Download(id="download-filtered-xlsx"),
                    dcc.Download(id="download-cleaned-xlsx"),
                ],
            ),
            html.Div(
                className="sidebar-footer",
                children=[
                    html.Small("Source: Group 3 Public Transport Dataset (N = 100 trips)"),
                ],
            ),
        ],
    )


def build_chart_card(
    graph_id: str,
    subtitle: str,
    header_extra: Any = None,
    col_lg: int = 6,
) -> dbc.Col:
    """Wrap a Plotly graph in a loading-enabled, cleanly padded template card."""
    card_children: list[Any] = []
    if header_extra is not None:
        card_children.append(
            html.Div(
                className="chart-card-meta",
                children=[html.Div(header_extra, className="chart-header-control")],
            )
        )
    card_children.append(
        dcc.Loading(
            type="circle",
            color="#3B5BDB",
            children=dcc.Graph(
                id=graph_id,
                config={
                    "displaylogo": False,
                    "modeBarButtonsToRemove": ["lasso2d", "select2d"],
                },
            ),
        )
    )
    card_children.append(html.Div(subtitle, className="chart-subtitle chart-caption"))

    return dbc.Col(
        html.Div(
            className="chart-card",
            children=card_children,
        ),
        xs=12,
        lg=col_lg,
        className="mb-3",
    )


def build_stats_table(df: pd.DataFrame, table_id: str) -> dash_table.DataTable:
    """Render a clean, formatted DataTable for descriptive stats or trip rows."""
    return dash_table.DataTable(
        id=table_id,
        columns=[{"name": col.replace("_", " "), "id": col} for col in df.columns],
        data=df.to_dict("records"),
        sort_action="native",
        filter_action="native" if len(df) > 10 else "none",
        page_size=12,
        style_table={"overflowX": "auto"},
        style_header={
            "backgroundColor": "#F1F5F9",
            "color": "#0F172A",
            "fontWeight": "600",
            "fontSize": "12px",
            "borderBottom": "2px solid #CBD5E1",
            "padding": "10px 12px",
            "textAlign": "left",
        },
        style_cell={
            "fontFamily": "Inter, Segoe UI, sans-serif",
            "fontSize": "12px",
            "color": "#334155",
            "padding": "8px 12px",
            "borderBottom": "1px solid #E2E8F0",
            "textAlign": "left",
            "whiteSpace": "nowrap",
        },
        style_data_conditional=[
            {"if": {"row_index": "odd"}, "backgroundColor": "#F8FAFC"},
        ],
    )
