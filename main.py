
import numpy as np

from config import (
    N_SIM,
    TIME_HORIZON,
    TIME_GRID,
    LAMBDAS,
    FAILURE_DISTRIBUTION,
    WEIBULL_SHAPES,
    WEIBULL_SCALES,
    C_PREVENTIVE,
    C_CORRECTIVE,
    C_DOWNTIME,
    INTERVALS,
    RANDOM_SEED,
)
from simulation import (
    generate_failure_times,
    system_failure_time,
    reliability_curve,
    summarize_system,
)
from maintenance import find_best_interval
from plots import (
    plot_reliability,
    plot_failure_histogram,
    plot_cost_vs_interval,
    plot_actions_vs_interval,
)


def main():
    np.random.seed(RANDOM_SEED)

    print("=" * 60)
    print("Monte Carlo System Reliability Project")
    print("=" * 60)

    # -------------------------------------------------
    # Part 1: Reliability simulation
    # -------------------------------------------------
    failure_times = generate_failure_times(
        n_sim=N_SIM,
        lambdas=LAMBDAS,
        distribution=FAILURE_DISTRIBUTION,
        weibull_shapes=WEIBULL_SHAPES,
        weibull_scales=WEIBULL_SCALES,
    )

    series_times = system_failure_time(failure_times, system_type="series")
    parallel_times = system_failure_time(failure_times, system_type="parallel")

    series_r = reliability_curve(series_times, TIME_GRID)
    parallel_r = reliability_curve(parallel_times, TIME_GRID)

    mission_time = 100

    series_summary = summarize_system(series_times, mission_time)
    parallel_summary = summarize_system(parallel_times, mission_time)

    print("\nSeries system summary:")
    for key, value in series_summary.items():
        print(f"  {key}: {value:.4f}")

    print("\nParallel system summary:")
    for key, value in parallel_summary.items():
        print(f"  {key}: {value:.4f}")

    # -------------------------------------------------
    # Part 2: Maintenance optimization
    # -------------------------------------------------
    results, best = find_best_interval(
        intervals=INTERVALS,
        n_sim=3000,
        lambdas=LAMBDAS,
        horizon=TIME_HORIZON,
        c_preventive=C_PREVENTIVE,
        c_corrective=C_CORRECTIVE,
        c_downtime=C_DOWNTIME,
        system_type="series",
        distribution=FAILURE_DISTRIBUTION,
        weibull_shapes=WEIBULL_SHAPES,
        weibull_scales=WEIBULL_SCALES,
    )

    print("\nBest preventive maintenance interval:")
    print(f"  interval: {best['interval']}")
    print(f"  avg_cost: {best['avg_cost']:.4f}")
    print(f"  std_cost: {best['std_cost']:.4f}")
    print(f"  avg_preventive_actions: {best['avg_preventive_actions']:.4f}")
    print(f"  avg_corrective_actions: {best['avg_corrective_actions']:.4f}")

    # -------------------------------------------------
    # Part 3: Plots
    # -------------------------------------------------
    plot_reliability(TIME_GRID, series_r, parallel_r)
    plot_failure_histogram(series_times, parallel_times)
    plot_cost_vs_interval(results)
    plot_actions_vs_interval(results)


if __name__ == "__main__":
    main()
