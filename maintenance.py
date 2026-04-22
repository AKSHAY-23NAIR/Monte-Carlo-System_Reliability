
import numpy as np


def simulate_one_maintenance_run(
    lambdas: list[float] | None,
    horizon: float,
    preventive_interval: float,
    c_preventive: float,
    c_corrective: float,
    c_downtime: float,
    system_type: str = "series",
    distribution: str = "exponential",
    weibull_shapes: list[float] | None = None,
    weibull_scales: list[float] | None = None,
) -> dict:
    """
    Simulate one maintenance run over a fixed time horizon.

    Parameters
    ----------
    lambdas : list[float] | None
        Component failure rates (used for exponential).
    horizon : float
        Total time to simulate.
    preventive_interval : float
        Replace preventively after this much time if no failure occurs first.
    c_preventive : float
        Preventive maintenance cost.
    c_corrective : float
        Corrective maintenance cost.
    c_downtime : float
        Downtime penalty when failure occurs.
    system_type : str
        'series' or 'parallel'.
    distribution : str
        "exponential" or "weibull".
    weibull_shapes : list[float] | None
        Weibull shape parameters k (used for weibull).
    weibull_scales : list[float] | None
        Weibull scale parameters eta (used for weibull).

    Returns
    -------
    dict
        Cost and event counts from one run.
    """
    if system_type == "series":
        reducer = np.min
    elif system_type == "parallel":
        reducer = np.max
    else:
        raise ValueError("system_type must be 'series' or 'parallel'")

    if distribution == "exponential":
        if lambdas is None:
            raise ValueError("lambdas must be provided for exponential distribution")
        inverse_lambdas = 1.0 / np.asarray(lambdas, dtype=float)

        def sample_component_failures():
            return np.random.exponential(scale=inverse_lambdas)

    elif distribution == "weibull":
        if weibull_shapes is None or weibull_scales is None:
            raise ValueError("weibull_shapes and weibull_scales must be provided for weibull distribution")
        shapes = np.asarray(weibull_shapes, dtype=float)
        scales = np.asarray(weibull_scales, dtype=float)
        if shapes.shape != scales.shape:
            raise ValueError("weibull_shapes and weibull_scales must have the same length")

        def sample_component_failures():
            return np.random.weibull(a=shapes) * scales

    else:
        raise ValueError("distribution must be 'exponential' or 'weibull'")

    current_time = 0.0
    total_cost = 0.0
    n_preventive = 0
    n_corrective = 0

    while current_time < horizon:
        component_failures = sample_component_failures()
        next_system_failure = reducer(component_failures)

        remaining_time = horizon - current_time

        # Stop if the next event would occur after the horizon
        if min(next_system_failure, preventive_interval) > remaining_time:
            break

        if next_system_failure < preventive_interval:
            # Failure happens first -> corrective maintenance
            current_time += next_system_failure
            total_cost += c_corrective + c_downtime
            n_corrective += 1
        else:
            # Preventive replacement happens first
            current_time += preventive_interval
            total_cost += c_preventive
            n_preventive += 1

    return {
        "total_cost": total_cost,
        "n_preventive": n_preventive,
        "n_corrective": n_corrective,
    }


def average_cost(
    n_sim: int,
    lambdas: list[float] | None,
    horizon: float,
    preventive_interval: float,
    c_preventive: float,
    c_corrective: float,
    c_downtime: float,
    system_type: str = "series",
    distribution: str = "exponential",
    weibull_shapes: list[float] | None = None,
    weibull_scales: list[float] | None = None,
) -> dict:
    """
    Estimate average maintenance outcomes over many Monte Carlo runs.

    Returns
    -------
    dict
        Average cost and event counts.
    """
    costs = np.empty(n_sim, dtype=float)
    preventive_counts = np.empty(n_sim, dtype=float)
    corrective_counts = np.empty(n_sim, dtype=float)

    for i in range(n_sim):
        result = simulate_one_maintenance_run(
            lambdas=lambdas,
            horizon=horizon,
            preventive_interval=preventive_interval,
            c_preventive=c_preventive,
            c_corrective=c_corrective,
            c_downtime=c_downtime,
            system_type=system_type,
            distribution=distribution,
            weibull_shapes=weibull_shapes,
            weibull_scales=weibull_scales,
        )
        costs[i] = result["total_cost"]
        preventive_counts[i] = result["n_preventive"]
        corrective_counts[i] = result["n_corrective"]

    return {
        "avg_cost": float(np.mean(costs)),
        "std_cost": float(np.std(costs)),
        "avg_preventive_actions": float(np.mean(preventive_counts)),
        "avg_corrective_actions": float(np.mean(corrective_counts)),
    }


def find_best_interval(
    intervals,
    n_sim: int,
    lambdas: list[float] | None,
    horizon: float,
    c_preventive: float,
    c_corrective: float,
    c_downtime: float,
    system_type: str = "series",
    distribution: str = "exponential",
    weibull_shapes: list[float] | None = None,
    weibull_scales: list[float] | None = None,
):
    """
    Evaluate multiple preventive maintenance intervals and return results.
    """
    results = []

    for interval in intervals:
        metrics = average_cost(
            n_sim=n_sim,
            lambdas=lambdas,
            horizon=horizon,
            preventive_interval=interval,
            c_preventive=c_preventive,
            c_corrective=c_corrective,
            c_downtime=c_downtime,
            system_type=system_type,
            distribution=distribution,
            weibull_shapes=weibull_shapes,
            weibull_scales=weibull_scales,
        )
        results.append({
            "interval": interval,
            **metrics,
        })

    best = min(results, key=lambda x: x["avg_cost"])
    return results, best
