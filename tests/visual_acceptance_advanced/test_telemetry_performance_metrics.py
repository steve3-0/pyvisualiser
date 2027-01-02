from pyvisualiser.core.telemetry import TelemetryEngine


def test_percentiles_and_maximum_are_reported():
    telemetry = TelemetryEngine(sample_window=10)
    for loop_ms in (10.0, 20.0, 30.0, 40.0, 100.0):
        telemetry.record_frame(1.0, loop_ms - 2.0, 1.0, 60.0, 60.0)

    metrics = telemetry.get_metrics()
    assert metrics["sample_count"] == 5
    assert metrics["loop_p50_ms"] == 30.0
    assert metrics["loop_p95_ms"] == 88.0
    assert metrics["loop_p99_ms"] == 97.6
    assert metrics["loop_max_ms"] == 100.0


def test_component_p95_metrics_are_reported():
    telemetry = TelemetryEngine(sample_window=10)
    for value in (1.0, 2.0, 3.0, 4.0, 5.0):
        telemetry.record_frame(value, value * 2, value * 3, 60.0, 60.0)

    metrics = telemetry.get_metrics()
    assert metrics["audio_p95_ms"] == 4.8
    assert metrics["draw_p95_ms"] == 9.6
    assert metrics["render_p95_ms"] == 14.4


def test_rolling_window_bounds_samples_and_over_budget_count():
    telemetry = TelemetryEngine(sample_window=3)
    for loop_ms in (5.0, 20.0, 25.0, 30.0, 5.0):
        telemetry.record_frame(0.0, loop_ms, 0.0, 60.0, 60.0)

    metrics = telemetry.get_metrics()
    assert metrics["total_frames"] == 5
    assert metrics["sample_count"] == 3
    assert metrics["window_over_budget_frames"] == 2
    assert metrics["over_budget_frames"] == 3
    assert metrics["dropped_frames"] >= 0


def test_default_sample_window_is_ten_seconds_at_sixty_fps():
    telemetry = TelemetryEngine()
    assert telemetry.sample_window == 600


def test_process_rss_metric_is_present_and_non_negative():
    metrics = TelemetryEngine().get_metrics()
    assert metrics["process_rss_mb"] >= 0.0
