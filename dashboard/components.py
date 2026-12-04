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


def _build_nav_button(label: str, btn_id: str, icon_name: str, active: bool = False) -> html.Button:
    """Create a sidebar navigation pill button with icon and label."""
    cls = "nav-item active" if active else "nav-item"
    return html.Button(
        id=btn_id,
        n_clicks=0,
        className=cls,
        children=[
            html.Span(className=f"ui-icon ui-icon-{icon_name} nav-icon"),
            html.Span(label, className="nav-label"),
        ],
    )


def _build_filter_block(
    label: str,
    dropdown_id: str,
    select_all_id: str,
    options: list[str],
    all_summary_label: str,
    placeholder: str,
) -> html.Div:
    """Create a labeled multi-select filter with compact summary and Select All action."""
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
                closeOnSelect=False,
                placeholder=placeholder,
                clearable=True,
                labels={"selected_count": all_summary_label},
                className="filter-dropdown",
            ),
        ],
    )


def build_sidebar(df: pd.DataFrame) -> html.Aside:
    """Build the dashboard control sidebar containing navigation, structured filters, and exports."""
    routes = sorted(df["Route"].unique().tolist())
    vehicle_types = sorted(df["Vehicle_Type"].unique().tolist())
    peak_periods = sorted(df["Peak_Period"].unique().tolist())
    on_time_statuses = ["Yes", "No"]
    min_date = df["Date"].min().date()
    max_date = df["Date"].max().date()

    trip_filters = html.Div(
        className="filter-group-stack",
        children=[
            _build_filter_block(
                "Route",
                "filter-route",
                "btn-all-routes",
                routes,
                f"All {len(routes)} routes selected",
                "No routes selected",
            ),
            _build_filter_block(
                "Vehicle Type",
                "filter-vehicle",
                "btn-all-vehicles",
                vehicle_types,
                f"All {len(vehicle_types)} vehicle types selected",
                "No vehicle types selected",
            ),
            _build_filter_block(
                "Peak Period",
                "filter-peak",
                "btn-all-peaks",
                peak_periods,
                f"All {len(peak_periods)} peak periods selected",
                "No periods selected",
            ),
        ],
    )

    performance_filters = html.Div(
        className="filter-group-stack",
        children=[
            _build_filter_block(
                "On-Time Status",
                "filter-ontime",
                "btn-all-ontime",
                on_time_statuses,
                "All statuses (Yes, No)",
                "No status selected",
            ),
        ],
    )

    return html.Aside(
        className="sidebar",
        children=[
            html.Div(
                className="sidebar-brand",
                children=[
                    dcc.Link(
                        id="sidebar-brand-home-link",
                        href="/",
                        refresh=False,
                        className="brand-home-link",
                        children=[
                            html.Div(
                                className="brand-row",
                                children=[
                                    html.Div(
                                        className="brand-logo-mark",
                                        children=[html.Span(className="ui-icon ui-icon-transit")],
                                    ),
                                    html.Div([
                                        html.H2("TransitDeck", className="brand-title"),
                                        html.Span("Public Transport", className="brand-subtitle"),
                                    ]),
                                ],
                            ),
                        ],
                    ),
                ],
            ),
            html.Div(
                className="sidebar-section sidebar-menu-section",
                children=[
                    html.Div("MENU", className="sidebar-section-label"),
                    html.Nav(
                        className="sidebar-nav",
                        children=[
                            _build_nav_button("Dashboard", "nav-overview", "grid", active=True),
                            _build_nav_button("Analytics", "nav-charts", "chart", active=False),
                            _build_nav_button("Statistics", "nav-stats", "table", active=False),
                            _build_nav_button("Trip Records", "nav-records", "list", active=False),
                        ],
                    ),
                ],
            ),
            html.Div(
                className="sidebar-filter-shell",
                children=[
                    html.Div(
                        className="sidebar-section-head sidebar-filter-header",
                        children=[
                            html.Span("FILTERS", className="sidebar-section-label mb-0"),
                        ],
                    ),
                    html.Div(
                        className="filter-date-section",
                        children=[
                            html.Div(
                                className="filter-label-row",
                                children=[
                                    html.Label("Date Filter", className="filter-label"),
                                    html.Span(
                                        "Full period",
                                        id="filter-date-summary",
                                        className="filter-status-hint",
                                    ),
                                ],
                            ),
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
                    html.Div(
                        className="sidebar-filters-scroll",
                        children=[
                            dbc.Accordion(
                                id="filter-accordion",
                                always_open=True,
                                start_collapsed=True,
                                flush=True,
                                className="filter-accordion",
                                children=[
                                    dbc.AccordionItem(
                                        id="accordion-trip-item",
                                        item_id="group-trip",
                                        title="Trip Characteristics · All active",
                                        children=trip_filters,
                                    ),
                                    dbc.AccordionItem(
                                        id="accordion-perf-item",
                                        item_id="group-perf",
                                        title="Performance Filter · All",
                                        children=performance_filters,
                                    ),
                                ],
                            ),
                        ],
                    ),
                    html.Div(
                        className="sidebar-filter-footer",
                        children=[
                            dbc.Button(
                                "Reset All Filters",
                                id="btn-reset-filters",
                                color="light",
                                className="w-100 reset-btn",
                                n_clicks=0,
                            ),
                        ],
                    ),
                ],
            ),
            html.Div(
                className="sidebar-export-card",
                children=[
                    html.Div(
                        className="export-card-head",
                        children=[
                            html.Div(
                                className="export-card-icon",
                                children=[html.Span(className="ui-icon ui-icon-download")],
                            ),
                            html.Div([
                                html.Div("Export Reports", className="export-card-title"),
                                html.Div(
                                    f"Source: {len(df)} scheduled trips",
                                    className="export-card-sub",
                                ),
                            ]),
                        ],
                    ),
                    dbc.Button(
                        "Download Filtered (.xlsx)",
                        id="btn-download-filtered",
                        color="primary",
                        className="w-100 export-btn-primary mb-2",
                        n_clicks=0,
                    ),
                    dbc.Button(
                        "Download Cleaned (.xlsx)",
                        id="btn-download-cleaned",
                        color="dark",
                        className="w-100 export-btn-secondary",
                        n_clicks=0,
                    ),
                    dcc.Download(id="download-filtered-xlsx"),
                    dcc.Download(id="download-cleaned-xlsx"),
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
    """Render a clean, template-styled DataTable for descriptive stats or trip rows."""
    return dash_table.DataTable(
        id=table_id,
        columns=[{"name": col.replace("_", " "), "id": col} for col in df.columns],
        data=df.to_dict("records"),
        sort_action="native",
        filter_action="native" if len(df) > 10 else "none",
        page_size=12,
        style_table={"overflowX": "auto"},
        style_header={
            "backgroundColor": "#F8FAFC",
            "color": "#475569",
            "fontWeight": "600",
            "fontSize": "11.5px",
            "textTransform": "uppercase",
            "letterSpacing": "0.03em",
            "borderTop": "1px solid #E5E7EB",
            "borderBottom": "1px solid #E5E7EB",
            "padding": "10px 12px",
            "textAlign": "left",
        },
        style_cell={
            "fontFamily": "Inter, Segoe UI, -apple-system, sans-serif",
            "fontSize": "12.5px",
            "color": "#0F172A",
            "padding": "9px 12px",
            "borderBottom": "1px solid #F1F5F9",
            "borderLeft": "none",
            "borderRight": "none",
            "textAlign": "left",
            "whiteSpace": "nowrap",
        },
        style_data_conditional=[
            {"if": {"row_index": "odd"}, "backgroundColor": "#FAFBFD"},
        ],
    )
