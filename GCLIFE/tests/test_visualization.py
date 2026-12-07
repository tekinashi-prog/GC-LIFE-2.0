"""Optional plot checks using a headless Matplotlib backend."""
import importlib.util
import unittest

from trendlyzer import MovingAverageSmoother, TimeSeries, plot_series


@unittest.skipUnless(importlib.util.find_spec("matplotlib"), "Install the plots extra")
class PlotTests(unittest.TestCase):
    """Verify chart data independently of the display."""

    def setUp(self):
        """Close each test figure even when an assertion fails."""
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        figure, self.ax = plt.subplots()
        self.addCleanup(plt.close, figure)

    def test_alignment_and_flag(self):
        """A moving average starts later while the flag stays on its original day."""
        series = TimeSeries([10] * 11 + [100], range(1, 13))
        ax = plot_series(series, smoother=MovingAverageSmoother(), ax=self.ax)
        self.assertIs(ax, self.ax)
        self.assertEqual(list(ax.lines[1].get_xdata()), list(range(3, 13)))
        self.assertEqual(ax.collections[0].get_offsets().tolist(), [[12, 100]])

    def test_observations_only(self):
        """A short unflagged series needs just the observed line."""
        ax = plot_series(TimeSeries([1, 2], [1, 2]), ax=self.ax)
        self.assertEqual(len(ax.lines), 1)
        self.assertEqual(len(ax.collections), 0)
