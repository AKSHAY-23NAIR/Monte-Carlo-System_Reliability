
import numpy as np


def generate_failure_times(
    n_sim: int,
    lambdas: list[float] | None = None,
    distribution: str = "exponential",
    weibull_shapes: list[float] | None = None,
    weibull_scales: list[float] | None = None,
) -> np.ndarray:
    """
    Generate component failure times for many Monte Carlo runs.

    Parameters
    ----------
    n_sim : int
        Number of simulations.
    lambdas : list[float] | None
        Failure rates for each component (used for exponential).
    distribution : str
        "exponential" or "weibull".
    weibull_shapes : list[float] | None
        Weibull shape parameters k (used for weibull).
    weibull_scales : list[float] | None
        Weibull scale parameters eta (used for weibull).

    Returns
    -------
    np.ndarray
        Array of shape (n_sim, n_components).
        Each row is one simulation run.
        Each column is one component's failure time.
    """
    if distribution == "exponential":
        if lambdas is None:
            raise ValueError("lambdas must be provided for exponential distribution")
        scales = 1.0 / np.asarray(lambdas, dtype=float)
        return np.random.exponential(scale=scales, size=(n_sim, len(scales)))

    if distribution == "weibull":
        if weibull_shapes is None or weibull_scales is None:
            raise ValueError("weibull_shapes and weibull_scales must be provided for weibull distribution")
        shapes = np.asarray(weibull_shapes, dtype=float)
        scales = np.asarray(weibull_scales, dtype=float)
        if shapes.shape != scales.shape:
            raise ValueError("weibull_shapes and weibull_scales must have the same length")
        return np.random.weibull(a=shapes, size=(n_sim, len(shapes))) * scales

    raise ValueError("distribution must be 'exponential' or 'weibull'")


def system_failure_time(failure_times: np.ndarray, system_type: str = "series") -> np.ndarray:
    """
    Convert component failure times into system failure times.

    Parameters
    ----------
    failure_times : np.ndarray
        Matrix of component failure times.
    system_type : str
        'series' or 'parallel'.

    Returns
    -------
    np.ndarray
        System failure time for each simulation run.
    """
    if system_type == "series":
        # System fails when first component fails
        return np.min(failure_times, axis=1)

    if system_type == "parallel":
        # System fails when last component fails
        return np.max(failure_times, axis=1)

    raise ValueError("system_type must be 'series' or 'parallel'")


def reliability_curve(system_times: np.ndarray, time_grid: np.ndarray) -> np.ndarray:
    """
    Estimate reliability R(t) = P(T > t).

    Parameters
    ----------
    system_times : np.ndarray
        Simulated system failure times.
    time_grid : np.ndarray
        Time values at which to estimate reliability.

    Returns
    -------
    np.ndarray
        Reliability values corresponding to time_grid.
    """
    sorted_times = np.sort(system_times)
    n = sorted_times.size

    # For each t, find how many failures are <= t; survivors are the rest.
    failed_by_t = np.searchsorted(sorted_times, time_grid, side="right")
    return (n - failed_by_t) / n


def summarize_system(system_times: np.ndarray, mission_time: float) -> dict:
    """
    Compute summary statistics for simulated system failure times.

    Parameters
    ----------
    system_times : np.ndarray
        Simulated system failure times.
    mission_time : float
        Mission deadline of interest.

    Returns
    -------
    dict
        Summary metrics.
    """
    return {
        "mttf": float(np.mean(system_times)),
        "median_failure_time": float(np.median(system_times)),
        "failure_probability_before_mission": float(np.mean(system_times <= mission_time)),
        "survival_probability_at_mission": float(np.mean(system_times > mission_time)),
    }
