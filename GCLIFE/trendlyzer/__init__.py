"""Lightweight time-series analysis for regularly spaced numeric time points."""
from .timeseries import TimeSeries
from .smoothers import BaseSmoother, MovingAverageSmoother, ExponentialSmoother
from .analyzers import BaseAnalyzer, StatisticsAnalyzer, TrendAnalyzer, AnomalyAnalyzer
from .pipeline import AnalysisPipeline, AnalysisResult

from .visualization import plot_series

__version__ = "0.2.0"
