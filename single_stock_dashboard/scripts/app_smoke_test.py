"""Headless smoke test: drive app.py with Streamlit's AppTest framework.

Simulates entering a ticker and clicking Run analysis, then asserts the app
renders without an uncaught exception. Requires internet access.

Usage: python scripts/app_smoke_test.py [TICKER]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from streamlit.testing.v1 import AppTest

ticker = sys.argv[1] if len(sys.argv) > 1 else "AAPL"

at = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "app.py"),
                       default_timeout=180)
at.run()
assert not at.exception, f"Exception on initial load: {at.exception}"
print("initial load: OK (landing page shown)")

at.text_input[0].set_value(ticker)
at.button[0].set_value(True)
at.run()
assert not at.exception, f"Exception after run: {at.exception}"

titles = [t.value for t in at.title]
metrics = [(m.label, m.value) for m in at.metric]
print(f"title: {titles}")
print(f"metrics rendered: {len(metrics)}")
for label, value in metrics:
    print(f"  {label}: {value}")
n_errors = len(at.error)
print(f"st.error blocks: {n_errors}")
assert len(metrics) >= 8, "Expected at least 8 summary metric cards"
assert n_errors == 0, f"App showed errors: {[e.value for e in at.error]}"
print("SMOKE TEST PASSED")
