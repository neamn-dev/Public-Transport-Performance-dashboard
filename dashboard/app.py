"""Interactive Dash application for Group 3 — Public Transport Performance."""

from __future__ import annotations

import io
from pathlib import Path
import sys

import dash
from dash import Input, Output, State, ctx, dcc, html, no_update
import dash_bootstrap_components as dbc
import pandas as pd

# Ensure project root is importable when launched via `py dashboard/app.py`
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.charts import (  # noqa: E402
    PALETTE,
    create_duration_by_route_chart,
    create_monthly_trend_chart,
    create_ontime_comparison_chart,
    create_passengers_by_route_chart,
    create_passengers_vs_revenue_scatter,
    create_revenue_share_pie_chart,
)
from dashboard.components import (  # noqa: E402
    build_chart_card,
    build_kpi_card,
    build_sidebar,
    build_stats_table,
)
from dashboard.data_processing import (  # noqa: E402
    CLEANED_DATA_PATH,
    calculate_kpis,
    compute_descriptive_stats,
    compute_frequency_table,
    filter_data,
    load_or_prepare_cleaned_data,
)
from dashboard.landing import build_landing_page  # noqa: E402

# Load or build the cleaned dataset once at startup; callbacks treat it as read-only.
DATA_FRAME = load_or_prepare_cleaned_data()
BASELINE_KPIS = calculate_kpis(DATA_FRAME, baseline_df=DATA_FRAME)
PREVIEW_ASSET_PATH = PROJECT_ROOT / "dashboard" / "assets" / "dashboard-preview.png"
ALL_ROUTES = sorted(DATA_FRAME["Route"].unique().tolist())
ALL_VEHICLES = sorted(DATA_FRAME["Vehicle_Type"].unique().tolist())
ALL_PEAKS = sorted(DATA_FRAME["Peak_Period"].unique().tolist())
ALL_ONTIME = ["Yes", "No"]
MIN_DATE = DATA_FRAME["Date"].min().date()
MAX_DATE = DATA_FRAME["Date"].max().date()

TABLE_DISPLAY_COLUMNS = [
    "Trip_ID",
    "Date",
    "Route",
    "Vehicle_Type",
    "Peak_Period",
    "Passengers",
    "Trip_Duration_Min",
    "Fuel_Used_L",
    "On_Time",
    "Fare_Revenue_ETB",
    "Fare_Per_Passenger_ETB",
    "Duration_Outlier_Flag",
]


def _format_table_records(df: pd.DataFrame) -> list[dict]:
    """Format filtered records for clean display in Dash DataTable."""
    if df.empty:
        return []
    view = df[TABLE_DISPLAY_COLUMNS].copy()
    view["Date"] = view["Date"].dt.strftime("%Y-%m-%d")
    return view.to_dict("records")


def _build_dashboard_layout() -> html.Div:
    """Build the interactive TransitDeck dashboard layout (/dashboard)."""
    ontime_dimension_toggle = dbc.RadioItems(
        id="ontime-groupby-radio",
        options=[
            {"label": "By Route", "value": "Route"},
            {"label": "By Peak Period", "value": "Peak_Period"},
            {"label": "By Vehicle", "value": "Vehicle_Type"},
        ],
        value="Route",
        inline=True,
        className="ontime-radio segmented-pill-group",
    )

    pie_dimension_toggle = dbc.RadioItems(
        id="pie-groupby-radio",
        options=[
            {"label": "By Route", "value": "Route"},
            {"label": "By Vehicle", "value": "Vehicle_Type"},
            {"label": "By Peak", "value": "Peak_Period"},
        ],
        value="Route",
        inline=True,
        className="ontime-radio segmented-pill-group",
    )

    return html.Div(
        className="app-shell",
        children=[
            build_sidebar(DATA_FRAME),
            html.Main(
                className="main-content",
                children=[
                    html.Header(
                        className="page-header",
                        children=[
                            html.Div(
                                className="page-header-left",
                                children=[
                                    html.H1(
                                        "Public Transport Performance",
                                        className="page-title",
                                    ),
                                    html.P(
                                        "Operational analysis of ridership, trip duration, fuel efficiency, "
                                        "on-time reliability, and fare revenue across 5 urban transit routes "
                                        f"({MIN_DATE} to {MAX_DATE}).",
                                        className="page-subtitle",
                                    ),
                                ],
                            ),
                            html.Div(
                                className="header-actions",
                                children=[
                                    dcc.Link(
                                        id="dashboard-back-home-link",
                                        href="/",
                                        refresh=False,
                                        className="header-home-btn",
                                        children=[
                                            html.Span(className="ui-icon ui-icon-home"),
                                            html.Span("Home"),
                                        ],
                                    ),
                                    html.Div(id="header-scope-badge", className="header-meta-badge"),
                                    html.Div(
                                        className="header-profile-pill",
                                        children=[
                                            html.Span("G3", className="profile-avatar"),
                                            html.Div([
                                                html.Div("Group 3", className="profile-name"),
                                                html.Div("Transit Analytics", className="profile-role"),
                                            ]),
                                        ],
                                    ),
                                ],
                            ),
                        ],
                    ),
                    html.Div(id="empty-state-container"),
                    dbc.Row(
                        className="kpi-row",
                        children=[
                            build_kpi_card(
                                "Total Passengers",
                                "kpi-passengers-value",
                                "kpi-passengers-sub",
                                PALETTE["blue"],
                                "Ridership",
                                icon_name="users",
                                is_hero=True,
                            ),
                            build_kpi_card(
                                "On-Time Rate",
                                "kpi-ontime-value",
                                "kpi-ontime-sub",
                                PALETTE["teal"],
                                "Reliability",
                                icon_name="clock",
                            ),
                            build_kpi_card(
                                "Total Fare Revenue",
                                "kpi-revenue-value",
                                "kpi-revenue-sub",
                                PALETTE["amber"],
                                "ETB",
                                icon_name="wallet",
                            ),
                            build_kpi_card(
                                "Avg Trip Duration",
                                "kpi-duration-value",
                                "kpi-duration-sub",
                                PALETTE["slate"],
                                "Operations",
                                icon_name="route",
                            ),
                        ],
                    ),
                    html.Div(
                        id="section-charts",
                        className="dashboard-section",
                        children=[
                            dbc.Row(
                                children=[
                                    build_chart_card(
                                        "chart-passengers-route",
                                        "Cumulative passenger volume and mean occupancy across routes",
                                        col_lg=6,
                                    ),
                                    build_chart_card(
                                        "chart-duration-route",
                                        "Trip duration spread (min), median, IQR, and flagged outliers",
                                        col_lg=6,
                                    ),
                                ]
                            ),
                            dbc.Row(
                                children=[
                                    build_chart_card(
                                        "chart-ontime-comparison",
                                        "Schedule adherence split by operational dimension",
                                        header_extra=ontime_dimension_toggle,
                                        col_lg=6,
                                    ),
                                    build_chart_card(
                                        "chart-monthly-trend",
                                        "Monthly revenue trajectory overlaid with on-time reliability",
                                        col_lg=6,
                                    ),
                                ]
                            ),
                            dbc.Row(
                                children=[
                                    build_chart_card(
                                        "chart-passengers-revenue",
                                        "Trip-level passenger load, fare revenue, vehicle class, and punctuality",
                                        col_lg=6,
                                    ),
                                    build_chart_card(
                                        "chart-revenue-pie",
                                        "Proportional fare revenue distribution across active trips",
                                        header_extra=pie_dimension_toggle,
                                        col_lg=6,
                                    ),
                                ]
                            ),
                        ],
                    ),
                    html.Div(
                        id="section-tables",
                        className="panel-card",
                        children=[
                            dbc.Tabs(
                                id="analytics-tabs",
                                active_tab="tab-stats",
                                className="template-tabs",
                                children=[
                                    dbc.Tab(
                                        label="Dataset Overview & Summary Statistics",
                                        tab_id="tab-stats",
                                        children=[
                                            html.Div(
                                                className="pt-3",
                                                children=[
                                                    html.H5(
                                                        "Numerical Descriptive Statistics (Filtered Scope)",
                                                        className="section-table-title mb-2",
                                                    ),
                                                    build_stats_table(
                                                        compute_descriptive_stats(DATA_FRAME).drop(
                                                            columns=["Column"]
                                                        ),
                                                        "table-descriptive-stats",
                                                    ),
                                                    dbc.Row(
                                                        className="mt-4",
                                                        children=[
                                                            dbc.Col(
                                                                [
                                                                    html.H6(
                                                                        "Route Frequency Distribution",
                                                                        className="section-table-subtitle mb-2",
                                                                    ),
                                                                    build_stats_table(
                                                                        compute_frequency_table(
                                                                            DATA_FRAME, "Route"
                                                                        ),
                                                                        "table-freq-route",
                                                                    ),
                                                                ],
                                                                xs=12,
                                                                lg=4,
                                                                className="mb-3",
                                                            ),
                                                            dbc.Col(
                                                                [
                                                                    html.H6(
                                                                        "Vehicle Type Distribution",
                                                                        className="section-table-subtitle mb-2",
                                                                    ),
                                                                    build_stats_table(
                                                                        compute_frequency_table(
                                                                            DATA_FRAME, "Vehicle_Type"
                                                                        ),
                                                                        "table-freq-vehicle",
                                                                    ),
                                                                ],
                                                                xs=12,
                                                                lg=4,
                                                                className="mb-3",
                                                            ),
                                                            dbc.Col(
                                                                [
                                                                    html.H6(
                                                                        "Peak Period Distribution",
                                                                        className="section-table-subtitle mb-2",
                                                                    ),
                                                                    build_stats_table(
                                                                        compute_frequency_table(
                                                                            DATA_FRAME, "Peak_Period"
                                                                        ),
                                                                        "table-freq-peak",
                                                                    ),
                                                                ],
                                                                xs=12,
                                                                lg=4,
                                                                className="mb-3",
                                                            ),
                                                        ],
                                                    ),
                                                ],
                                            )
                                        ],
                                    ),
                                    dbc.Tab(
                                        label="Trip Records Explorer",
                                        tab_id="tab-records",
                                        children=[
                                            html.Div(
                                                className="pt-3",
                                                children=[
                                                    html.P(
                                                        "Interactive trip-level table reflecting all active sidebar filters.",
                                                        className="text-muted small mb-2",
                                                    ),
                                                    build_stats_table(
                                                        pd.DataFrame(_format_table_records(DATA_FRAME)),
                                                        "table-trip-records",
                                                    ),
                                                ],
                                            )
                                        ],
                                    ),
                                ],
                            )
                        ],
                    ),
                ],
            ),
        ],
    )


GOOGLE_FONTS_URL = (
    "https://fonts.googleapis.com/css2?"
    "family=Inter:wght@400;500;600;700&"
    "family=Plus+Jakarta+Sans:wght@600;700;800&display=swap"
)


def create_dash_app() -> dash.Dash:
    """Construct and configure the multi-page TransitDeck Dash application."""
    app = dash.Dash(
        __name__,
        external_stylesheets=[dbc.themes.BOOTSTRAP, GOOGLE_FONTS_URL],
        meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
        title="TransitDeck · Public Transport Performance",
        suppress_callback_exceptions=True,
    )

    preview_src = (
        app.get_asset_url("dashboard-preview.png")
        if PREVIEW_ASSET_PATH.exists()
        else None
    )
    landing_layout = build_landing_page(DATA_FRAME, BASELINE_KPIS, preview_src=preview_src)
    dashboard_layout = _build_dashboard_layout()

    app.layout = html.Div(
        [
            dcc.Location(id="url", refresh=False),
            html.Div(id="page-content", children=landing_layout),
        ]
    )
    app.validation_layout = html.Div(
        [
            dcc.Location(id="url", refresh=False),
            landing_layout,
            dashboard_layout,
        ]
    )

    @app.callback(
        Output("page-content", "children"),
        Input("url", "pathname"),
    )
    def display_page(pathname: str | None):
        normalized = (pathname or "/").rstrip("/") or "/"
        if normalized == "/dashboard":
            return dashboard_layout
        return landing_layout

    _register_callbacks(app)
    return app


def _register_callbacks(app: dash.Dash) -> None:
    """Register interactive navigation, filter, visualization, and download callbacks."""

    @app.callback(
        Output("nav-overview", "className"),
        Output("nav-charts", "className"),
        Output("nav-stats", "className"),
        Output("nav-records", "className"),
        Output("section-charts", "className"),
        Output("section-tables", "className"),
        Output("analytics-tabs", "active_tab"),
        Input("nav-overview", "n_clicks"),
        Input("nav-charts", "n_clicks"),
        Input("nav-stats", "n_clicks"),
        Input("nav-records", "n_clicks"),
        prevent_initial_call=True,
    )
    def handle_sidebar_navigation(_ov, _ch, _st, _rc):
        trigger = ctx.triggered_id
        nav_classes = [
            "nav-item active" if trigger == nav_id else "nav-item"
            for nav_id in ("nav-overview", "nav-charts", "nav-stats", "nav-records")
        ]
        if trigger == "nav-charts":
            return (*nav_classes, "dashboard-section", "panel-card is-hidden", no_update)
        if trigger == "nav-stats":
            return (*nav_classes, "dashboard-section is-hidden", "panel-card", "tab-stats")
        if trigger == "nav-records":
            return (*nav_classes, "dashboard-section is-hidden", "panel-card", "tab-records")
        return (*nav_classes, "dashboard-section", "panel-card", no_update)

    @app.callback(
        Output("filter-date-range", "start_date"),
        Output("filter-date-range", "end_date"),
        Output("filter-route", "value"),
        Output("filter-vehicle", "value"),
        Output("filter-peak", "value"),
        Output("filter-ontime", "value"),
        Input("btn-reset-filters", "n_clicks"),
        Input("btn-all-routes", "n_clicks"),
        Input("btn-all-vehicles", "n_clicks"),
        Input("btn-all-peaks", "n_clicks"),
        Input("btn-all-ontime", "n_clicks"),
        State("filter-date-range", "start_date"),
        State("filter-date-range", "end_date"),
        State("filter-route", "value"),
        State("filter-vehicle", "value"),
        State("filter-peak", "value"),
        State("filter-ontime", "value"),
        prevent_initial_call=True,
    )
    def handle_filter_controls(
        _reset_clicks,
        _all_routes_clicks,
        _all_vehicles_clicks,
        _all_peaks_clicks,
        _all_ontime_clicks,
        cur_start,
        cur_end,
        cur_routes,
        cur_vehicles,
        cur_peaks,
        cur_ontime,
    ):
        trigger = ctx.triggered_id
        if trigger == "btn-reset-filters":
            return MIN_DATE, MAX_DATE, ALL_ROUTES, ALL_VEHICLES, ALL_PEAKS, ALL_ONTIME
        if trigger == "btn-all-routes":
            return cur_start, cur_end, ALL_ROUTES, cur_vehicles, cur_peaks, cur_ontime
        if trigger == "btn-all-vehicles":
            return cur_start, cur_end, cur_routes, ALL_VEHICLES, cur_peaks, cur_ontime
        if trigger == "btn-all-peaks":
            return cur_start, cur_end, cur_routes, cur_vehicles, ALL_PEAKS, cur_ontime
        if trigger == "btn-all-ontime":
            return cur_start, cur_end, cur_routes, cur_vehicles, cur_peaks, ALL_ONTIME
        return cur_start, cur_end, cur_routes, cur_vehicles, cur_peaks, cur_ontime

    @app.callback(
        Output("filter-date-summary", "children"),
        Output("accordion-trip-item", "title"),
        Output("accordion-perf-item", "title"),
        Output("filter-route", "labels"),
        Output("filter-vehicle", "labels"),
        Output("filter-peak", "labels"),
        Output("filter-ontime", "labels"),
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-route", "value"),
        Input("filter-vehicle", "value"),
        Input("filter-peak", "value"),
        Input("filter-ontime", "value"),
    )
    def update_filter_group_summaries(
        start_date,
        end_date,
        routes,
        vehicle_types,
        peak_periods,
        on_time_statuses,
    ):
        is_full_date = (
            str(start_date)[:10] == str(MIN_DATE)
            and str(end_date)[:10] == str(MAX_DATE)
        )
        date_hint = "Full period" if is_full_date else "Custom range"

        r_vals = routes or []
        v_vals = vehicle_types or []
        p_vals = peak_periods or []
        o_vals = on_time_statuses or []

        trip_modified = sum([
            len(r_vals) != len(ALL_ROUTES),
            len(v_vals) != len(ALL_VEHICLES),
            len(p_vals) != len(ALL_PEAKS),
        ])
        trip_title = (
            "Trip Characteristics · All active"
            if trip_modified == 0
            else f"Trip Characteristics · {trip_modified} filtered"
        )

        if len(o_vals) == len(ALL_ONTIME):
            perf_title = "Performance Filter · All"
        elif len(o_vals) == 1:
            perf_title = f"Performance Filter · {o_vals[0]} only"
        else:
            perf_title = "Performance Filter · None"

        route_lbl = (
            f"All {len(ALL_ROUTES)} routes selected"
            if len(r_vals) == len(ALL_ROUTES)
            else "{num_selected} routes selected"
        )
        veh_lbl = (
            f"All {len(ALL_VEHICLES)} vehicle types selected"
            if len(v_vals) == len(ALL_VEHICLES)
            else "{num_selected} vehicle types selected"
        )
        peak_lbl = (
            f"All {len(ALL_PEAKS)} peak periods selected"
            if len(p_vals) == len(ALL_PEAKS)
            else "{num_selected} peak periods selected"
        )
        ontime_lbl = (
            "All statuses (Yes, No)"
            if len(o_vals) == len(ALL_ONTIME)
            else "{num_selected} statuses selected"
        )

        return (
            date_hint,
            trip_title,
            perf_title,
            {"selected_count": route_lbl},
            {"selected_count": veh_lbl},
            {"selected_count": peak_lbl},
            {"selected_count": ontime_lbl},
        )

    @app.callback(
        Output("header-scope-badge", "children"),
        Output("empty-state-container", "children"),
        Output("kpi-passengers-value", "children"),
        Output("kpi-passengers-sub", "children"),
        Output("kpi-ontime-value", "children"),
        Output("kpi-ontime-sub", "children"),
        Output("kpi-revenue-value", "children"),
        Output("kpi-revenue-sub", "children"),
        Output("kpi-duration-value", "children"),
        Output("kpi-duration-sub", "children"),
        Output("chart-passengers-route", "figure"),
        Output("chart-duration-route", "figure"),
        Output("chart-ontime-comparison", "figure"),
        Output("chart-monthly-trend", "figure"),
        Output("chart-passengers-revenue", "figure"),
        Output("table-descriptive-stats", "data"),
        Output("table-freq-route", "data"),
        Output("table-freq-vehicle", "data"),
        Output("table-freq-peak", "data"),
        Output("table-trip-records", "data"),
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-route", "value"),
        Input("filter-vehicle", "value"),
        Input("filter-peak", "value"),
        Input("filter-ontime", "value"),
        Input("ontime-groupby-radio", "value"),
    )
    def update_dashboard(
        start_date,
        end_date,
        routes,
        vehicle_types,
        peak_periods,
        on_time_statuses,
        ontime_groupby,
    ):
        try:
            filtered = filter_data(
                DATA_FRAME,
                routes=routes,
                vehicle_types=vehicle_types,
                peak_periods=peak_periods,
                on_time_statuses=on_time_statuses,
                start_date=start_date,
                end_date=end_date,
            )
            kpis = calculate_kpis(filtered, baseline_df=DATA_FRAME)
        except Exception as exc:
            error_alert = dbc.Alert(
                f"Unable to process active filter selection: {exc}",
                color="danger",
                className="empty-alert mb-3",
            )
            empty_df = DATA_FRAME.iloc[0:0]
            return (
                "Filter Error",
                error_alert,
                "0",
                "Check filter selection",
                "0.0%",
                "0 on-time · 0 delayed",
                "0 ETB",
                "Avg 0.0 ETB/trip",
                "0.0 min",
                "0.0 pax/L fuel efficiency",
                create_passengers_by_route_chart(empty_df),
                create_duration_by_route_chart(empty_df),
                create_ontime_comparison_chart(empty_df, ontime_groupby),
                create_monthly_trend_chart(empty_df),
                create_passengers_vs_revenue_scatter(empty_df),
                [],
                [],
                [],
                [],
                [],
            )

        badge_text = f"Active Sample: {kpis['total_trips']} Trips · {kpis['total_fuel_used']:.1f} L Fuel"

        empty_banner = None
        if filtered.empty:
            empty_banner = dbc.Alert(
                "No trips match the active filter combination. Adjust one or more filters or click 'Reset All Filters'.",
                color="warning",
                className="empty-alert mb-3",
            )

        stats_df = compute_descriptive_stats(filtered)
        if not stats_df.empty:
            stats_df = stats_df.drop(columns=["Column"])

        return (
            badge_text,
            empty_banner,
            f"{kpis['total_passengers']:,}",
            f"Avg {kpis['avg_passengers']:.1f} passengers/trip across {kpis['total_trips']} trips",
            f"{kpis['on_time_rate']:.1f}%",
            f"{kpis['on_time_trips']} on-time vs. {kpis['delayed_trips']} delayed trips",
            f"{kpis['total_fare_revenue']:,} ETB",
            f"Avg {kpis['avg_fare_revenue']:.1f} ETB/trip",
            f"{kpis['avg_trip_duration']:.1f} min",
            f"Fuel efficiency: {kpis['passengers_per_liter']:.2f} pax/L ({kpis['avg_fuel_used']:.2f} L/trip)",
            create_passengers_by_route_chart(filtered),
            create_duration_by_route_chart(filtered),
            create_ontime_comparison_chart(filtered, ontime_groupby),
            create_monthly_trend_chart(filtered),
            create_passengers_vs_revenue_scatter(filtered),
            stats_df.to_dict("records"),
            compute_frequency_table(filtered, "Route").to_dict("records"),
            compute_frequency_table(filtered, "Vehicle_Type").to_dict("records"),
            compute_frequency_table(filtered, "Peak_Period").to_dict("records"),
            _format_table_records(filtered),
        )

    @app.callback(
        Output("chart-revenue-pie", "figure"),
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
        Input("filter-route", "value"),
        Input("filter-vehicle", "value"),
        Input("filter-peak", "value"),
        Input("filter-ontime", "value"),
        Input("pie-groupby-radio", "value"),
    )
    def update_revenue_pie_chart(
        start_date,
        end_date,
        routes,
        vehicle_types,
        peak_periods,
        on_time_statuses,
        pie_groupby,
    ):
        try:
            filtered = filter_data(
                DATA_FRAME,
                routes=routes,
                vehicle_types=vehicle_types,
                peak_periods=peak_periods,
                on_time_statuses=on_time_statuses,
                start_date=start_date,
                end_date=end_date,
            )
        except Exception:
            return create_revenue_share_pie_chart(DATA_FRAME.iloc[0:0], pie_groupby)
        return create_revenue_share_pie_chart(filtered, pie_groupby)

    @app.callback(
        Output("download-filtered-xlsx", "data"),
        Input("btn-download-filtered", "n_clicks"),
        State("filter-date-range", "start_date"),
        State("filter-date-range", "end_date"),
        State("filter-route", "value"),
        State("filter-vehicle", "value"),
        State("filter-peak", "value"),
        State("filter-ontime", "value"),
        prevent_initial_call=True,
    )
    def download_filtered_excel(
        _n_clicks,
        start_date,
        end_date,
        routes,
        vehicle_types,
        peak_periods,
        on_time_statuses,
    ):
        filtered = filter_data(
            DATA_FRAME,
            routes=routes,
            vehicle_types=vehicle_types,
            peak_periods=peak_periods,
            on_time_statuses=on_time_statuses,
            start_date=start_date,
            end_date=end_date,
        )
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            filtered.to_excel(writer, sheet_name="Filtered_Transport_Data", index=False)
        buffer.seek(0)
        return dcc.send_bytes(buffer.getvalue(), "filtered_public_transport_data.xlsx")

    @app.callback(
        Output("download-cleaned-xlsx", "data"),
        Input("btn-download-cleaned", "n_clicks"),
        prevent_initial_call=True,
    )
    def download_cleaned_excel(_n_clicks):
        return dcc.send_file(str(CLEANED_DATA_PATH), filename="cleaned_dataset.xlsx")


app = create_dash_app()
server = app.server

if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=8050)
