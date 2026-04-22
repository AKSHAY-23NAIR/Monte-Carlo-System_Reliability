
import matplotlib.pyplot as plt
import numpy as np


def plot_reliability(time_grid, series_r, parallel_r):
    plt.figure(figsize=(8, 5))
    plt.plot(time_grid, series_r, label="Series System")
    plt.plot(time_grid, parallel_r, label="Parallel System")
    plt.xlabel("Time")
    plt.ylabel("Reliability R(t)")
    plt.title("Reliability Curve")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()


def plot_failure_histogram(series_times, parallel_times):
    plt.figure(figsize=(8, 5))
    plt.hist(series_times, bins=40, alpha=0.6, label="Series System")
    plt.hist(parallel_times, bins=40, alpha=0.6, label="Parallel System")
    plt.xlabel("System Failure Time")
    plt.ylabel("Frequency")
    plt.title("Histogram of Simulated System Failure Times")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()


def plot_cost_vs_interval(results):
    intervals = [r["interval"] for r in results]
    avg_costs = [r["avg_cost"] for r in results]

    plt.figure(figsize=(8, 5))
    plt.plot(intervals, avg_costs, marker="o")
    plt.xlabel("Preventive Maintenance Interval")
    plt.ylabel("Expected Cost")
    plt.title("Cost vs Preventive Maintenance Interval")
    plt.grid(True)
    plt.tight_layout()
    plt.show()


def plot_actions_vs_interval(results):
    intervals = [r["interval"] for r in results]
    preventive_actions = [r["avg_preventive_actions"] for r in results]
    corrective_actions = [r["avg_corrective_actions"] for r in results]

    plt.figure(figsize=(8, 5))
    plt.plot(intervals, preventive_actions, marker="o", label="Preventive Actions")
    plt.plot(intervals, corrective_actions, marker="o", label="Corrective Actions")
    plt.xlabel("Preventive Maintenance Interval")
    plt.ylabel("Average Number of Actions")
    plt.title("Maintenance Actions vs Interval")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()