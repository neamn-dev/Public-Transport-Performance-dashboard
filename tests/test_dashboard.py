"""Automated functional tests for the Public Transport Performance Dashboard."""

from __future__ import annotations

import base64
import io
import json
from pathlib import Path
import sys

import openpyxl
import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.app import DATA_FRAME, app  # noqa: E402
from dashboard.charts import (  # noqa: E402
    create_duration_by_route_chart,
    create_monthly_trend_chart,
    create_ontime_comparison_chart,
    create_passengers_by_route_chart,
    create_passengers_vs_revenue_scatter,
    create_revenue_share_pie_chart,
)
from dashboard.data_processing import (  # noqa: E402
    CLEANED_DATA_PATH,
    RAW_DATA_PATH,
    assess_data_quality,
    calculate_kpis,
    clean_and_prepare_data,
    compute_descriptive_stats,
    compute_frequency_table,
    export_cleaned_dataset,
    filter_data,
    inspect_workbook_sheets,
    load_raw_data,
)


def test_raw_workbook_intact_and_multi_sheet() -> None:
    sheets = inspect_workbook_sheets(RAW_DATA_PATH)
    assert len(sheets) == 4
    assert "Group3_Public_Transport" in sheets
    assert sheets["Group3_Public_Transport"]["rows"] == 100
    assert sheets["Group3_Public_Transport"]["columns"] == 10


def test_data_quality_and_cleaning_pipeline(tmp_path: Path) -> None:
    raw = load_raw_data(RAW_DATA_PATH)
    qa = assess_data_quality(raw)
    assert qa["total_missing"] == 0
    assert qa["exact_duplicates"] == 0
    assert qa["duplicate_trip_ids"] == 0
    assert qa["outlier_summary"]["Trip_Duration_Min"]["outlier_count"] == 2
    assert set(qa["outlier_summary"]["Trip_Duration_Min"]["outlier_trip_ids"]) == {
        "TRP027",
        "TRP064",
    }

    cleaned, log_df = clean_and_prepare_data(raw)
    assert len(cleaned) == 100
    assert "On_Time_Flag" in cleaned.columns
    assert "Fare_Per_Passenger_ETB" in cleaned.columns
    assert not log_df.empty

    assert CLEANED_DATA_PATH.exists()
    out_path = export_cleaned_dataset(cleaned, tmp_path / "cleaned_dataset.xlsx", log_df)
    assert out_path.exists()
    xl = pd.ExcelFile(out_path, engine="openpyxl")
    assert set(["Cleaned_Transport_Data", "Descriptive_Statistics", "Cleaning_Log"]).issubset(
        xl.sheet_names
    )


def test_kpis_descriptive_stats_and_filtering() -> None:
    kpis = calculate_kpis(DATA_FRAME)
    assert kpis["total_trips"] == 100
    assert kpis["total_passengers"] == 4402
    assert kpis["on_time_rate"] == 81.0
    assert kpis["total_fare_revenue"] == 59278
    assert kpis["avg_trip_duration"] == 36.1

    stats = compute_descriptive_stats(DATA_FRAME)
    assert list(stats["Column"]) == [
        "Passengers",
        "Trip_Duration_Min",
        "Fuel_Used_L",
        "Fare_Revenue_ETB",
    ]
    assert float(stats.loc[stats["Column"] == "Passengers", "Mean"].iloc[0]) == 44.02

    freq_route = compute_frequency_table(DATA_FRAME, "Route")
    assert int(freq_route["Trips"].sum()) == 100

    # Combined multi-filter test: Route 3 + Peak Period
    r3_peak = filter_data(DATA_FRAME, routes=["Route 3"], peak_periods=["Peak"])
    assert len(r3_peak) == 9
    r3_kpis = calculate_kpis(r3_peak, DATA_FRAME)
    assert r3_kpis["on_time_rate"] == 77.8

    # Empty filter test
    empty = filter_data(DATA_FRAME, routes=[])
    assert empty.empty
    empty_kpis = calculate_kpis(empty, DATA_FRAME)
    assert empty_kpis["total_trips"] == 0
    assert empty_kpis["on_time_rate"] == 0.0


def test_charts_render_non_empty_and_empty_states() -> None:
    for builder in [
        create_passengers_by_route_chart,
        create_duration_by_route_chart,
        create_ontime_comparison_chart,
        create_monthly_trend_chart,
        create_passengers_vs_revenue_scatter,
        create_revenue_share_pie_chart,
    ]:
        fig_full = builder(DATA_FRAME)
        assert len(fig_full.data) >= 1
        fig_empty = builder(DATA_FRAME.iloc[0:0])
        assert len(fig_empty.layout.annotations) == 1


def _find_callback_output(outputs_list: list[str]) -> str:
    """Resolve the multi-output callback key registered on Dash server."""
    for key in app.callback_map:
        if all(out in key for out in outputs_list):
            return key
    raise KeyError(f"Callback matching {outputs_list} not found in {list(app.callback_map.keys())}")


def test_dash_server_endpoints_and_callbacks() -> None:
    client = app.server.test_client()
    assert client.get("/").status_code == 200
    assert client.get("/_dash-layout").status_code == 200

    update_key = _find_callback_output(
        ["kpi-passengers-value.children", "chart-passengers-route.figure"]
    )

    # Invoke main update callback with Route 1 + Bus + Peak filter combination
    payload = {
        "output": update_key,
        "outputs": [
            {"id": item.split(".")[0], "property": item.split(".")[1]}
            for item in update_key.strip(".").split("...")
        ],
        "inputs": [
            {"id": "filter-date-range", "property": "start_date", "value": "2025-01-01"},
            {"id": "filter-date-range", "property": "end_date", "value": "2025-07-18"},
            {"id": "filter-route", "property": "value", "value": ["Route 1"]},
            {"id": "filter-vehicle", "property": "value", "value": ["Bus"]},
            {"id": "filter-peak", "property": "value", "value": ["Peak"]},
            {"id": "filter-ontime", "property": "value", "value": ["Yes", "No"]},
            {"id": "ontime-groupby-radio", "property": "value", "value": "Peak_Period"},
        ],
        "changedPropIds": ["filter-route.value"],
    }
    resp = client.post("/_dash-update-component", json=payload)
    assert resp.status_code == 200
    body = json.loads(resp.data)
    resp_data = body["response"]
    expected_subset = filter_data(
        DATA_FRAME, routes=["Route 1"], vehicle_types=["Bus"], peak_periods=["Peak"]
    )
    assert f"{len(expected_subset)} Trips" in resp_data["header-scope-badge"]["children"]
    assert resp_data["kpi-ontime-value"]["children"] == "100.0%"

    # Test empty filter state triggers warning banner
    payload["inputs"][2]["value"] = []
    resp_empty = client.post("/_dash-update-component", json=payload)
    assert resp_empty.status_code == 200
    empty_body = json.loads(resp_empty.data)["response"]
    assert empty_body["kpi-passengers-value"]["children"] == "0"
    assert empty_body["empty-state-container"]["children"] is not None

    # Test reset filters callback
    reset_key = _find_callback_output(
        ["filter-date-range.start_date", "filter-route.value", "filter-ontime.value"]
    )
    reset_payload = {
        "output": reset_key,
        "outputs": [
            {"id": item.split(".")[0], "property": item.split(".")[1]}
            for item in reset_key.strip(".").split("...")
        ],
        "inputs": [
            {"id": "btn-reset-filters", "property": "n_clicks", "value": 1},
            {"id": "btn-all-routes", "property": "n_clicks", "value": 0},
            {"id": "btn-all-vehicles", "property": "n_clicks", "value": 0},
            {"id": "btn-all-peaks", "property": "n_clicks", "value": 0},
            {"id": "btn-all-ontime", "property": "n_clicks", "value": 0},
        ],
        "state": [
            {"id": "filter-date-range", "property": "start_date", "value": "2025-03-01"},
            {"id": "filter-date-range", "property": "end_date", "value": "2025-04-01"},
            {"id": "filter-route", "property": "value", "value": ["Route 2"]},
            {"id": "filter-vehicle", "property": "value", "value": ["Bus"]},
            {"id": "filter-peak", "property": "value", "value": ["Peak"]},
            {"id": "filter-ontime", "property": "value", "value": ["Yes"]},
        ],
        "changedPropIds": ["btn-reset-filters.n_clicks"],
    }
    resp_reset = client.post("/_dash-update-component", json=reset_payload)
    assert resp_reset.status_code == 200
    reset_data = json.loads(resp_reset.data)["response"]
    assert len(reset_data["filter-route"]["value"]) == 5

    # Test filtered download endpoint returns valid Excel bytes
    dl_filtered_payload = {
        "output": "download-filtered-xlsx.data",
        "outputs": {"id": "download-filtered-xlsx", "property": "data"},
        "inputs": [{"id": "btn-download-filtered", "property": "n_clicks", "value": 1}],
        "state": [
            {"id": "filter-date-range", "property": "start_date", "value": "2025-01-01"},
            {"id": "filter-date-range", "property": "end_date", "value": "2025-07-18"},
            {"id": "filter-route", "property": "value", "value": ["Route 3"]},
            {"id": "filter-vehicle", "property": "value", "value": ["Bus", "Minibus"]},
            {"id": "filter-peak", "property": "value", "value": ["Peak", "Off-peak"]},
            {"id": "filter-ontime", "property": "value", "value": ["Yes", "No"]},
        ],
        "changedPropIds": ["btn-download-filtered.n_clicks"],
    }
    resp_dl = client.post("/_dash-update-component", json=dl_filtered_payload)
    assert resp_dl.status_code == 200
    dl_obj = json.loads(resp_dl.data)["response"]["download-filtered-xlsx"]["data"]
    assert dl_obj["filename"] == "filtered_public_transport_data.xlsx"
    xlsx_bytes = base64.b64decode(dl_obj["content"])
    wb = openpyxl.load_workbook(io.BytesIO(xlsx_bytes))
    assert wb["Filtered_Transport_Data"].max_row == 16  # 1 header + 15 Route 3 trips

    # Test cleaned dataset download endpoint
    dl_cleaned_payload = {
        "output": "download-cleaned-xlsx.data",
        "outputs": {"id": "download-cleaned-xlsx", "property": "data"},
        "inputs": [{"id": "btn-download-cleaned", "property": "n_clicks", "value": 1}],
        "changedPropIds": ["btn-download-cleaned.n_clicks"],
    }
    resp_dl_clean = client.post("/_dash-update-component", json=dl_cleaned_payload)
    assert resp_dl_clean.status_code == 200
    dl_clean_obj = json.loads(resp_dl_clean.data)["response"]["download-cleaned-xlsx"]["data"]
    assert dl_clean_obj["filename"] == "cleaned_dataset.xlsx"

    # Test pie chart callback across grouping dimensions
    pie_payload = {
        "output": "chart-revenue-pie.figure",
        "outputs": {"id": "chart-revenue-pie", "property": "figure"},
        "inputs": [
            {"id": "filter-date-range", "property": "start_date", "value": "2025-01-01"},
            {"id": "filter-date-range", "property": "end_date", "value": "2025-07-18"},
            {"id": "filter-route", "property": "value", "value": ["Route 1", "Route 2"]},
            {"id": "filter-vehicle", "property": "value", "value": ["Bus", "Minibus"]},
            {"id": "filter-peak", "property": "value", "value": ["Peak", "Off-peak"]},
            {"id": "filter-ontime", "property": "value", "value": ["Yes", "No"]},
            {"id": "pie-groupby-radio", "property": "value", "value": "Vehicle_Type"},
        ],
        "changedPropIds": ["pie-groupby-radio.value"],
    }
    resp_pie = client.post("/_dash-update-component", json=pie_payload)
    assert resp_pie.status_code == 200
    pie_fig = json.loads(resp_pie.data)["response"]["chart-revenue-pie"]["figure"]
    assert pie_fig["data"][0]["type"] == "pie"
    assert pie_fig["layout"]["title"]["text"] == "Fare Revenue Share by Vehicle Type"


def test_landing_page_default_and_multipage_routing() -> None:
    """Verify landing page renders at /, /dashboard opens the dashboard, and home return works."""
    client = app.server.test_client()
    assert client.get("/").status_code == 200
    assert client.get("/dashboard").status_code == 200

    # Default initial layout shows the TransitDeck landing page with Go to Dashboard CTAs
    layout_resp = client.get("/_dash-layout")
    assert layout_resp.status_code == 200
    layout_text = json.dumps(json.loads(layout_resp.data))
    assert "hero-go-dashboard-btn" in layout_text
    assert '"/dashboard"' in layout_text

    # Routing callback serves landing page for / and fallback routes
    for path in ("/", "/nonexistent-route"):
        route_payload = {
            "output": "page-content.children",
            "outputs": {"id": "page-content", "property": "children"},
            "inputs": [{"id": "url", "property": "pathname", "value": path}],
            "changedPropIds": ["url.pathname"],
        }
        res_home = client.post("/_dash-update-component", json=route_payload)
        assert res_home.status_code == 200
        home_text = res_home.data.decode("utf-8")
        assert "landing-page" in home_text
        assert "hero-go-dashboard-btn" in home_text

    # Routing callback serves full dashboard layout for /dashboard with Home return links
    dash_payload = {
        "output": "page-content.children",
        "outputs": {"id": "page-content", "property": "children"},
        "inputs": [{"id": "url", "property": "pathname", "value": "/dashboard"}],
        "changedPropIds": ["url.pathname"],
    }
    res_dash = client.post("/_dash-update-component", json=dash_payload)
    assert res_dash.status_code == 200
    dash_text = res_dash.data.decode("utf-8")
    assert "kpi-passengers-value" in dash_text
    assert "dashboard-back-home-link" in dash_text
    assert "sidebar-brand-home-link" in dash_text
