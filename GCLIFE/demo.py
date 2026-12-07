"""Analyze two simulated café sales records and optionally save a chart."""

import argparse

from trendlyzer import (
    AnalysisPipeline,
    AnomalyAnalyzer,
    ExponentialSmoother,
    MovingAverageSmoother,
    StatisticsAnalyzer,
    TimeSeries,
    TrendAnalyzer,
    plot_series,
)


def main():
    """Run the café examples and explain how to interpret their outputs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plot", metavar="FILE", help="Save the spike chart, e.g. sales.png")
    args = parser.parse_args()

    sales = TimeSeries([10, 12, 14, 16, 18], range(1, 6))
    average = MovingAverageSmoother(window=3)
    pipeline = AnalysisPipeline(
        sales, [StatisticsAnalyzer(), TrendAnalyzer(), AnomalyAnalyzer()], average
    )
    stats, trend, anomalies, smooth = pipeline.run()
    print("Five days of simulated café sales")
    print(f"Drinks sold: {sales.values}")
    print(f"Mean: {stats.value}   Median: {stats.details['median']}")
    print(f"Range: {stats.details['min']} to {stats.details['max']}")
    print(f"Population standard deviation: {stats.details['population_sd']:.2f}")
    print(f"Trend: {trend.value} ({trend.details['slope']:g} drinks per day)")
    print(f"Three-day averages: {smooth.value} on days {smooth.details['index']}")
    print("Exponential smoothing (alpha 0.5):", ExponentialSmoother(0.5).smooth(sales).values)
    if not anomalies.details["detectable"]:
        print("Five readings are too few to exceed the default absolute z-score cutoff of 3.")

    longer = TimeSeries([10] * 11 + [100], range(1, 13))
    result = AnomalyAnalyzer().analyze(longer)
    print("\nTwelve-day example: 11 days at 10 drinks, followed by a spike")
    for flag in result.details["flags"]:
        print(f"Day {flag['time']}: {flag['reading']} drinks (z = {flag['z']:.2f})")

    if args.plot:
        try:
            ax = plot_series(longer, smoother=average)
        except ImportError as error:
            parser.error(str(error))
        ax.set(title="Simulated café sales and three-day moving average",
               xlabel="Day", ylabel="Drinks sold")
        ax.figure.savefig(args.plot, dpi=180)
        print(f"Saved chart to {args.plot}")


if __name__ == "__main__":
    main()
