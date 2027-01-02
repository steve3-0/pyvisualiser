Phase 10 / Section 3A — telemetry performance metrics

Contents
- patches/telemetry-performance-metrics.patch: update the existing
  src/pyvisualiser/core/telemetry.py implementation.
- tests/visual_acceptance_advanced/test_telemetry_performance_metrics.py:
  focused acceptance tests for the new telemetry metrics.

Apply from the pyvisualiser repository root:
  git apply patches/telemetry-performance-metrics.patch

Then run:
  python -m pytest -q tests/visual_acceptance_advanced/test_telemetry_performance_metrics.py

The patch keeps existing metric keys and adds percentile, maximum, sample-count,
over-budget and process-RSS metrics. The default rolling window becomes 600
samples. Frame-drop accounting remains an estimate based on measured loop work;
it is not a measurement of actual display presentation misses or GPU execution.
