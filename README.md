# Monte Carlo Reliability & Maintenance Optimization

A production-style reliability engineering project that uses Monte Carlo simulation to:

- estimate system reliability over time,
- compare series vs. parallel system architectures,
- and optimize preventive maintenance intervals under explicit cost tradeoffs.

This repository demonstrates applied probability, simulation modeling, reliability analytics, and decision-oriented engineering communication.

## Executive Summary

Real systems fail under uncertainty. This project models that uncertainty directly and turns it into actionable maintenance decisions.

Using 10,000+ stochastic simulation runs, we estimate failure-time behavior for multi-component systems and compute reliability curves `R(t) = P(T > t)`. We then evaluate preventive replacement policies across candidate intervals and choose the interval with minimum expected cost, balancing preventive cost, corrective repairs, and downtime penalties.

With the current default configuration (Weibull component failures), the model shows:

- series architecture is highly failure-prone by mission time `t=100`,
- parallel architecture is substantially more robust,
- aggressive preventive maintenance (`interval=10`) minimizes expected total cost under the configured penalty structure.

## Problem Statement

Given a system composed of multiple components with uncertain failure times:

1. How reliable is the full system as time progresses?
2. How does architecture (`series` vs `parallel`) change risk?
3. What preventive maintenance interval minimizes long-run expected cost?

This project answers all three in a single reproducible workflow.

## Project Scope

### Reliability Analysis

- Simulates component failure times from parametric distributions (`exponential` or `weibull`)
- Aggregates component failures into system failures using architecture logic:
  - `series`: system fails at first component failure (`min`)
  - `parallel`: system fails at last component failure (`max`)
- Estimates reliability curves and mission-time survival/failure probabilities

### Maintenance Policy Optimization

- Simulates renewal-like operation over a fixed horizon
- Models two competing interventions:
  - preventive replacement at fixed interval
  - corrective replacement upon failure
- Computes expected cost and action frequencies across interval candidates
- Selects interval with minimum average cost

## Repository Structure

```text
Monte-Carlo-Reliability/
  config.py          # Centralized simulation and cost configuration
  simulation.py      # Failure sampling, system aggregation, reliability statistics
  maintenance.py     # Maintenance-run simulation and interval optimization
  plots.py           # Visualization utilities
  main.py            # End-to-end orchestrator
  requirements.txt   # Dependencies
```

## Modeling Approach

### 1. Failure-Time Generation

Implemented in [`simulation.py`](./simulation.py):

- Exponential model (constant hazard): `T ~ Exp(lambda)`
- Weibull model (non-constant hazard): `T = eta * W`, `W ~ Weibull(k)`

This enables both memoryless and aging-aware reliability scenarios.

### 2. System Failure Logic

For each simulation run:

- series system failure time = `min(component failure times)`
- parallel system failure time = `max(component failure times)`

This cleanly captures architecture-dependent risk propagation.

### 3. Reliability Estimation

For a time grid `t`:

- `R(t) = P(T_system > t)` estimated empirically from simulated system lifetimes.

### 4. Maintenance Cost Simulation

Implemented in [`maintenance.py`](./maintenance.py):

At each cycle, compare time-to-next-system-failure vs preventive interval:

- if failure occurs first -> corrective maintenance + downtime cost
- if interval occurs first -> preventive maintenance cost

Repeat until horizon reached, then aggregate outcomes over many simulations.

### 5. Interval Search

Evaluate all candidate intervals and return:

- full metrics per interval,
- best interval by minimum expected cost.

## Configuration (Default)

Current defaults in [`config.py`](./config.py):

- Simulations for reliability: `N_SIM = 10000`
- Time horizon: `300`
- Distribution: `weibull`
- Weibull shapes: `[1.5, 1.8, 2.0]`
- Weibull scales: `[120.0, 90.0, 70.0]`
- Costs:
  - `C_PREVENTIVE = 100`
  - `C_CORRECTIVE = 300`
  - `C_DOWNTIME = 1000`
- Candidate intervals: `10, 20, ..., 150`
- Random seed: `42` (reproducible baseline)

## How to Run

### Prerequisites

- Python 3.10+

### Setup

```bash
pip install -r requirements.txt
```

### Execute

```bash
python main.py
```

The script:

1. runs reliability simulation,
2. prints summary statistics,
3. runs maintenance optimization,
4. plots reliability/cost/action charts.

## Baseline Results (Captured from Current Code)

Run date: **2026-05-04**

### Reliability Summary

**Series system**

- `mttf`: **41.5831**
- `median_failure_time`: **38.1050**
- `failure_probability_before_mission (t=100)`: **0.9819**
- `survival_probability_at_mission (t=100)`: **0.0181**

**Parallel system**

- `mttf`: **133.3887**
- `median_failure_time`: **122.0390**
- `failure_probability_before_mission (t=100)`: **0.3283**
- `survival_probability_at_mission (t=100)`: **0.6717**

### Maintenance Optimization (Series, Weibull Scenario)

Best interval found:

- `interval`: **10**
- `avg_cost`: **5281.2667**
- `std_cost`: **1664.5787**
- `avg_preventive_actions`: **28.4463**
- `avg_corrective_actions`: **1.8743**

## Interpretation of Results

- Architecture matters: parallel redundancy dramatically shifts mission-time survival upward.
- Cost structure drives policy: with high downtime penalty, frequent preventive actions can be economically optimal.
- Reliability and economics are coupled: the maintenance policy outcome is directly tied to the system failure process assumptions.

## Recruiter-Focused Technical Highlights

This project demonstrates:

- probabilistic modeling with parametric lifetime distributions,
- vectorized Monte Carlo implementation in NumPy,
- reliability engineering metrics (MTTF, mission survival, reliability curves),
- maintenance policy optimization under uncertainty,
- reproducible experimentation via centralized config + fixed seed,
- clear modular design separating simulation, policy, plotting, and orchestration.

## Assumptions & Limitations

- Component failures are sampled independently.
- Post-maintenance state is treated as restored for the next cycle (no degradation carryover).
- Costs are fixed constants (no inflation, logistics, or resource constraints).
- Optimization is discrete over predefined interval candidates (not continuous).

These are reasonable for a first-principles decision model and can be extended for production environments.

## Suggested Extensions

- Add confidence intervals/bootstrapping for reliability and cost estimates.
- Model imperfect maintenance (as-good-as-new vs as-bad-as-old variants).
- Introduce correlated failures/common-cause shocks.
- Add k-out-of-n system structures.
- Export plots/results automatically to `outputs/` for reporting pipelines.
- Add automated tests and CI checks for reproducibility and regression safety.

## Reproducibility Notes

- Set `RANDOM_SEED` in [`config.py`](./config.py) for deterministic baseline comparisons.
- Modify distribution/cost/horizon parameters to run scenario analysis.
- Use the same seed and `N_SIM` when comparing policy alternatives to avoid noisy ranking changes.

## License

No license file is currently included in this repository. Add one (for example, MIT) before public distribution.
