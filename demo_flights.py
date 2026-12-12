"""Time-series demo on the seaborn 'flights' data (monthly airline passengers, 1949-1960).

data/flights.csv has the same columns as seaborn.load_dataset("flights"); to rebuild
it yourself:  sns.load_dataset("flights").to_csv("data/flights.csv", index=False)
"""
from trendlyzer import (TimeSeries, AnalysisPipeline, DescriptiveAnalyzer, RegressionTrendAnalyzer,
                        MannKendallAnalyzer, DecompositionAnalyzer, HoltWintersSmoother,
                        ExponentialSmoother, DoubleExponentialSmoother, ChainedSmoother,
                        BlendedSmoother, DeseasonalizedSmoother, MovingAverageSmoother,
                        TunedSmoother, compare_smoothers)
from trendlyzer.workflow import full_report


def main():
    """Show the one-call report, then build a custom pipeline and smoother experiment by hand."""
    flights = TimeSeries.from_csv("data/flights.csv", "passengers", label_columns=("year", "month"))

    # 1) Everything in one call (also available as: python -m trendlyzer data/flights.csv ...)
    report = full_report(flights, period=12)
    print(report)
    report.save("examples/flights_report.txt")
    report.save("examples/flights_report.md")
    report.save_csv("examples/tables")

    # 2) A custom pipeline: pick analyzers and a smoothing combination yourself
    combo = ChainedSmoother([MovingAverageSmoother(3), lambda s: DoubleExponentialSmoother.fit(s)])
    custom = AnalysisPipeline(flights, [DescriptiveAnalyzer(), RegressionTrendAnalyzer(period=12),
                                        MannKendallAnalyzer(12), DecompositionAnalyzer(12)], combo)
    print(custom.report("Custom pipeline: MA(3) then tuned Holt"))

    # 3) Your own smoother experiment
    mine = [("Holt-Winters (mult.)", TunedSmoother(lambda s: HoltWintersSmoother.fit(s, 12, "multiplicative"))),
            ("Deseasonalized EMA", DeseasonalizedSmoother(lambda s: ExponentialSmoother.fit(s), 12)),
            ("Blend of the two", BlendedSmoother([
                TunedSmoother(lambda s: HoltWintersSmoother.fit(s, 12, "multiplicative")),
                DeseasonalizedSmoother(lambda s: ExponentialSmoother.fit(s), 12)]))]
    print(compare_smoothers(flights, mine, holdout=12, folds=3).tables[0].to_text())


if __name__ == "__main__":
    main()
