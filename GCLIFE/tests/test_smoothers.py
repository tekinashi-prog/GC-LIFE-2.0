"""Boundary and alignment checks for both smoothing methods."""
import unittest

from trendlyzer import ExponentialSmoother, MovingAverageSmoother, TimeSeries


class SmoothingTests(unittest.TestCase):
    """Verify that each smoothed reading has the correct time."""

    def setUp(self):
        """Use non-unit time spacing and uneven sales changes."""
        self.series = TimeSeries([2, 8, 5, 9], [2, 4, 6, 8])

    def test_window_one(self):
        """A one-reading window preserves every observation."""
        self.assertEqual(MovingAverageSmoother(1).smooth(self.series), self.series)

    def test_full_window(self):
        """A full window ends at the last time point."""
        self.assertEqual(MovingAverageSmoother(4).smooth(self.series), TimeSeries([6], [8]))

    def test_nonunit_index(self):
        """Retain the end time of each complete window."""
        actual = MovingAverageSmoother(2).smooth(self.series)
        self.assertEqual(actual, TimeSeries([5, 6.5, 7], [4, 6, 8]))
        self.assertEqual(self.series.values, (2, 8, 5, 9))

    def test_invalid_window_types(self):
        """Reject negative, fractional and boolean window sizes."""
        for value in (-1, 1.5, True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                MovingAverageSmoother(value)

    def test_invalid_weights(self):
        """Reject zero, negative, boolean and nonfinite weights."""
        for value in (0, -1, True, float("inf"), float("nan")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                ExponentialSmoother(value)

    def test_alpha_one(self):
        """Full weight on each new reading preserves the input."""
        self.assertEqual(ExponentialSmoother(1).smooth(self.series), self.series)

    def test_asymmetric_weight(self):
        """A weight other than one half catches reversed weights."""
        result = ExponentialSmoother(0.25).smooth(self.series)
        self.assertEqual(result.values[:3], (2, 3.5, 3.875))
        self.assertEqual(result.index, self.series.index)

    def test_single_reading(self):
        """Both methods support a single observation with valid settings."""
        one = TimeSeries([7], [15])
        for smoother in (MovingAverageSmoother(1), ExponentialSmoother()):
            self.assertEqual(smoother.smooth(one), one)
