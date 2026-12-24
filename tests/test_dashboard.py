"""Run every dashboard page headlessly and fail on any exception.

Streamlit's AppTest executes the real script against the real warehouse, so a
broken query or a broken chart is caught without a browser.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest

streamlit = pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    "dashboard/Overview.py",
    "dashboard/pages/1_Revenue_and_Growth.py",
    "dashboard/pages/2_Customers.py",
    "dashboard/pages/3_Products.py",
    "dashboard/pages/4_Delivery_and_Payments.py",
]


@pytest.fixture(autouse=True)
def _needs_db():
    if not os.environ.get("DATABASE_URL"):
        pytest.skip("DATABASE_URL is not set; dashboard tests need the warehouse")


@pytest.mark.parametrize("page", PAGES)
def test_page_runs_without_exception(page: str):
    at = AppTest.from_file(str(ROOT / page), default_timeout=90)
    at.run()
    assert not at.exception, f"{page} raised {[e.value for e in at.exception]}"
    assert not at.error, f"{page} showed an error: {[e.value for e in at.error]}"
    assert at.title, f"{page} rendered no title"


def test_filters_change_the_numbers():
    at = AppTest.from_file(str(ROOT / "dashboard/Overview.py"), default_timeout=90)
    at.run()
    before = {m.label: m.value for m in at.metric}

    slider = at.select_slider[0]
    first_month = slider.value[0]
    slider.set_value((first_month, first_month))
    at.run()
    after = {m.label: m.value for m in at.metric}
    assert before["Orders"] != after["Orders"], "changing the period did not change the order count"
    assert not at.exception

    state = at.multiselect[0]
    state.set_value([state.options[0]])
    at.run()
    filtered = {m.label: m.value for m in at.metric}
    assert filtered["Orders"] != after["Orders"], "the state filter did not change the order count"
    assert not at.exception


def test_empty_result_is_handled():
    """A period with no revenue orders must show a message, not a traceback."""
    at = AppTest.from_file(str(ROOT / "dashboard/Overview.py"), default_timeout=90)
    at.run()
    # 2016-11 has no orders at all in the extract
    at.select_slider[0].set_value((__import__("datetime").date(2016, 11, 1),
                                   __import__("datetime").date(2016, 11, 1)))
    at.run()
    assert not at.exception
    assert any("No orders" in i.value for i in at.info) or not at.metric
