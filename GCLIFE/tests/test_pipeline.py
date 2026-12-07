"""Integration checks for pipelines and result objects."""
import unittest

from trendlyzer import (
    AnalysisPipeline, AnomalyAnalyzer, MovingAverageSmoother,
    StatisticsAnalyzer, TimeSeries, TrendAnalyzer,
)


class PipelineTests(unittest.TestCase):
    """Check how the pipeline coordinates its components."""

    def setUp(self):
        """Create a short series with a negative trend."""
        self.series = TimeSeries([9, 7, 5], [1, 2, 3])

    def test_without_smoother(self):
        """Return only requested analyses, in the supplied order."""
        pipeline = AnalysisPipeline(self.series, [TrendAnalyzer(), StatisticsAnalyzer()])
        self.assertEqual([r.value for r in pipeline.run()], ["downward", 7])

    def test_smoothing_only(self):
        """Support a pipeline that only computes a moving average."""
        pipeline = AnalysisPipeline(self.series, [], MovingAverageSmoother(2))
        self.assertEqual(pipeline.run()[0].to_dict(), {
            "label": "Smoothed", "value": (8, 6), "details": {"index": (2, 3)}
        })

    def test_repeatable_runs(self):
        """Repeated runs reuse even a one-time iterable of analyzers."""
        pipeline = AnalysisPipeline(self.series, iter([TrendAnalyzer()]))
        self.assertEqual(pipeline.run(), pipeline.run())
        self.assertIn("downward", pipeline.summary())

    def test_spike_survives_smoothing(self):
        """Detect spikes on original readings even when smoothing reduces them."""
        series = TimeSeries([10] * 11 + [100], range(1, 13))
        flags, smooth = AnalysisPipeline(series, [AnomalyAnalyzer()], MovingAverageSmoother()).run()
        self.assertEqual(flags.details["flags"][0]["reading"], 100)
        self.assertEqual(smooth.value[-1], 40)

    def test_export_is_independent(self):
        """Editing a nested export must preserve the original result."""
        result = AnomalyAnalyzer().analyze(self.series)
        exported = result.to_dict()
        exported["details"]["flags"].append("edited")
        self.assertEqual(result.details["flags"], [])
