"""Clean, spacious landing page components for TransitDeck Public Transport Analytics."""

from __future__ import annotations

from typing import Any

from dash import dcc, html
import pandas as pd



_CAPABILITIES: list[dict[str, str]] = [
    {
        "title": "Smart Multi-Filtering",
        "description": "Filter trips by date range, route, vehicle class, peak period, and on-time status.",
        "icon": "sliders",
        "tone": "cobalt",
    },
    {
        "title": "Interactive Visualizations",
        "description": "Compare ridership, trip duration spread, monthly reliability, and revenue share.",
        "icon": "chart",
        "tone": "teal",
    },
    {
        "title": "Stats & Trip Explorer",
        "description": "Inspect live summary statistics, frequency tables, and searchable trip records.",
        "icon": "table",
        "tone": "amber",
    },
    {
        "title": "One-Click Excel Exports",
        "description": "Download filtered slices or the full cleaned dataset directly as .xlsx workbooks.",
        "icon": "download",
        "tone": "slate",
    },
]


def _build_landing_kpi_card(
    title: str,
    value: str,
    subtext: str,
    badge_text: str,
    icon_name: str,
    is_hero: bool = False,
    tone: str = "cobalt",
) -> html.Div:
    """Build a snapshot KPI card styled consistently with TransitDeck's dashboard."""
    card_cls = "landing-kpi-card landing-kpi-card--hero" if is_hero else "landing-kpi-card"
    icon_cls = "landing-kpi-icon" if is_hero else f"landing-kpi-icon landing-kpi-icon--{tone}"
    return html.Div(
        className=card_cls,
        children=[
            html.Div(
                className="landing-kpi-top",
                children=[
                    html.Div(
                        className=icon_cls,
                        children=[html.Span(className=f"ui-icon ui-icon-{icon_name}")],
                    ),
                    html.Span(badge_text, className="landing-kpi-badge"),
                ],
            ),
            html.Div(title, className="landing-kpi-label"),
            html.Div(value, className="landing-kpi-value"),
            html.Div(subtext, className="landing-kpi-subtext"),
        ],
    )


def _build_capability_card(item: dict[str, str]) -> html.Div:
    """Render a concise capability card with icon, short title, and one-line summary."""
    return html.Div(
        className="landing-cap-card",
        children=[
            html.Div(
                className=f"landing-cap-icon landing-cap-icon--{item['tone']}",
                children=[html.Span(className=f"ui-icon ui-icon-{item['icon']}")],
            ),
            html.H3(item["title"], className="landing-cap-title"),
            html.P(item["description"], className="landing-cap-desc"),
        ],
    )


def _build_preview_window(preview_src: str | None, kpis: dict[str, Any], card_id: str) -> html.Div:
    """Render a clean framed preview of the live TransitDeck dashboard."""
    if preview_src:
        visual_body: Any = html.Img(
            src=preview_src,
            alt="TransitDeck live analytics dashboard preview showing KPI cards and Plotly charts",
            className="landing-preview-img",
        )
    else:
        visual_body = html.Div(
            className="landing-preview-fallback",
            children=[
                html.Div("TransitDeck Live Analytics Workspace", className="fw-bold mb-1"),
                html.Span(
                    f"{kpis['total_trips']} scheduled trips · {kpis['on_time_rate']:.1f}% on-time rate",
                    className="text-muted small",
                ),
            ],
        )

    return html.Div(
        id=card_id,
        className="landing-preview-frame",
        children=[
            html.Div(
                className="landing-browser-bar",
                children=[
                    html.Div(
                        className="landing-browser-dots",
                        children=[html.Span(), html.Span(), html.Span()],
                    ),
                    html.Div("transitdeck /dashboard", className="landing-browser-url"),
                ],
            ),
            html.Div(className="landing-preview-media", children=[visual_body]),
        ],
    )


def build_landing_page(
    df: pd.DataFrame,
    kpis: dict[str, Any],
    preview_src: str | None = None,
) -> html.Div:
    """Build the clean, spacious TransitDeck landing page with single-purpose actions."""
    route_count = df["Route"].nunique() if not df.empty else 5
    if not df.empty:
        date_window = f"{df['Date'].min().strftime('%b %Y')} – {df['Date'].max().strftime('%b %Y')}"
    else:
        date_window = "Jan 2025 – Jul 2025"

    navbar = html.Header(
        className="landing-navbar-wrap",
        children=[
            html.Div(
                className="landing-container landing-navbar",
                children=[
                    dcc.Link(
                        href="/",
                        refresh=False,
                        id="landing-brand-link",
                        className="landing-brand",
                        children=[
                            html.Div(
                                className="brand-logo-mark",
                                children=[html.Span(className="ui-icon ui-icon-transit")],
                            ),
                            html.Div([
                                html.Span("TransitDeck", className="brand-title"),
                                html.Span("Public Transport", className="brand-subtitle"),
                            ]),
                        ],
                    ),
                    html.Nav(
                        className="landing-nav-links",
                        children=[
                            html.A("Preview", href="#preview", className="landing-nav-link"),
                            html.A("Overview", href="#overview", className="landing-nav-link"),
                            html.A("Capabilities", href="#capabilities", className="landing-nav-link"),
                        ],
                    ),
                ],
            )
        ],
    )

    hero = html.Section(
        className="landing-hero-section",
        children=[
            html.Div(
                className="landing-container landing-hero-centered",
                children=[
                    html.Span(
                        "GROUP 3 · PUBLIC TRANSPORT ANALYTICS",
                        className="landing-eyebrow",
                    ),
                    html.H1(
                        "Urban transit performance, clear at a glance.",
                        className="landing-hero-title",
                    ),
                    html.P(
                        "Monitor ridership, schedule reliability, travel durations, fuel efficiency, "
                        "and fare revenue across five urban routes in one interactive workspace.",
                        className="landing-hero-lead",
                    ),
                    html.Div(
                        className="landing-cta-group",
                        children=[
                            dcc.Link(
                                id="hero-go-dashboard-btn",
                                href="/dashboard",
                                refresh=False,
                                className="landing-btn landing-btn-primary landing-btn-lg",
                                children=[
                                    html.Span("Go to Dashboard"),
                                    html.Span(className="ui-icon ui-icon-arrow-right landing-btn-icon"),
                                ],
                            ),
                        ],
                    ),
                    html.Div(
                        className="landing-fact-chips",
                        children=[
                            html.Span(f"{kpis['total_trips']} Scheduled Trips", className="landing-fact-chip"),
                            html.Span(f"{route_count} Urban Routes · Bus & Minibus", className="landing-fact-chip"),
                            html.Span(date_window, className="landing-fact-chip"),
                        ],
                    ),
                ],
            )
        ],
    )

    preview_showcase = html.Section(
        id="preview",
        className="landing-preview-section",
        children=[
            html.Div(
                className="landing-container",
                children=[
                    html.Div(
                        className="landing-preview-showcase",
                        children=[
                            _build_preview_window(preview_src, kpis, "landing-hero-preview"),
                        ],
                    )
                ],
            )
        ],
    )

    overview = html.Section(
        id="overview",
        className="landing-section",
        children=[
            html.Div(
                className="landing-container",
                children=[
                    html.Div(
                        className="landing-section-head landing-section-head--centered",
                        children=[
                            html.Span("PROJECT OVERVIEW", className="landing-section-kicker"),
                            html.H2(
                                "Live dataset snapshot",
                                className="landing-section-title",
                            ),
                            html.P(
                                "Built directly on the validated Group 3 transport dataset—every KPI and chart stays synchronized.",
                                className="landing-section-subtitle",
                            ),
                        ],
                    ),
                    html.Div(
                        className="landing-kpi-grid",
                        children=[
                            _build_landing_kpi_card(
                                "Total Passengers",
                                f"{kpis['total_passengers']:,}",
                                f"Avg {kpis['avg_passengers']:.1f} passengers/trip",
                                "Ridership",
                                "users",
                                is_hero=True,
                            ),
                            _build_landing_kpi_card(
                                "On-Time Rate",
                                f"{kpis['on_time_rate']:.1f}%",
                                f"{kpis['on_time_trips']} on-time vs. {kpis['delayed_trips']} delayed",
                                "Reliability",
                                "clock",
                                tone="teal",
                            ),
                            _build_landing_kpi_card(
                                "Total Fare Revenue",
                                f"{kpis['total_fare_revenue']:,} ETB",
                                f"Avg {kpis['avg_fare_revenue']:.1f} ETB/trip",
                                "ETB",
                                "wallet",
                                tone="amber",
                            ),
                            _build_landing_kpi_card(
                                "Avg Trip Duration",
                                f"{kpis['avg_trip_duration']:.1f} min",
                                f"Efficiency: {kpis['passengers_per_liter']:.2f} pax/L",
                                "Operations",
                                "route",
                                tone="slate",
                            ),
                        ],
                    ),
                ],
            )
        ],
    )

    capabilities = html.Section(
        id="capabilities",
        className="landing-section landing-section--alt",
        children=[
            html.Div(
                className="landing-container",
                children=[
                    html.Div(
                        className="landing-section-head landing-section-head--centered",
                        children=[
                            html.Span("ANALYTICAL CAPABILITIES", className="landing-section-kicker"),
                            html.H2(
                                "Everything inside the dashboard",
                                className="landing-section-title",
                            ),
                            html.P(
                                "Four focused workflows designed for fast operational analysis.",
                                className="landing-section-subtitle",
                            ),
                        ],
                    ),
                    html.Div(
                        className="landing-cap-grid",
                        children=[_build_capability_card(item) for item in _CAPABILITIES],
                    ),
                ],
            )
        ],
    )

    footer = html.Footer(
        className="landing-footer",
        children=[
            html.Div(
                className="landing-container landing-footer-inner",
                children=[
                    html.Div(
                        className="landing-footer-brand",
                        children=[
                            html.Div(
                                className="brand-logo-mark brand-logo-mark--sm",
                                children=[html.Span(className="ui-icon ui-icon-transit")],
                            ),
                            html.Div([
                                html.Div("TransitDeck", className="landing-footer-title"),
                                html.Div(
                                    "Group 3 · Public Transport Performance",
                                    className="landing-footer-sub",
                                ),
                            ]),
                        ],
                    ),
                    html.Div(
                        "Python · Dash · Plotly · Pandas · OpenPyXL",
                        className="landing-footer-stack",
                    ),
                ],
            )
        ],
    )

    return html.Div(
        id="landing-page",
        className="landing-shell",
        children=[navbar, hero, preview_showcase, overview, capabilities, footer],
    )
