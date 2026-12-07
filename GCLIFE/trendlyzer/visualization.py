"""Optional charts for a series and its analysis results."""

from .analyzers import AnomalyAnalyzer


def plot_series(series, *, smoother=None, threshold=3, ax=None):
    """Plot observations, optional smoothing and flags on the original time axis.

    Install the plots extra to enable this function. Pass an existing Matplotlib
    Axes to combine charts. The returned Axes can be labeled or saved by the caller.
    Anomalies always refer to the original observations.
    """
    try:
        import matplotlib.pyplot as plt
    except ModuleNotFoundError as error:
        if error.name != "matplotlib":
            raise
        raise ImportError("Install plotting support with pip install 'trendlyzer[plots]'.") from error

    flags = AnomalyAnalyzer(threshold).analyze(series).details["flags"]
    smoothed = smoother.smooth(series) if smoother is not None else None
    if ax is None:
        _, ax = plt.subplots(figsize=(9, 4.8), layout="constrained")
    ax.plot(series.index, series.values, "o-", color="#155d75", label="Observed")
    if smoothed is not None:
        ax.plot(smoothed.index, smoothed.values, "s--", color="#198469", label="Smoothed")
    if flags:
        ax.scatter([flag["time"] for flag in flags], [flag["reading"] for flag in flags],
                   marker="D", s=90, color="#bd4117", label="Flagged observation", zorder=4)
    ax.set(xlabel="Time", ylabel="Value")
    ax.grid(axis="y", alpha=0.2)
    ax.legend()
    return ax
