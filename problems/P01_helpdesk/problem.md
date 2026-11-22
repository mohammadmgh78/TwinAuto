# P01: Two-Server Help Desk

**Purpose:** the first, simplest test problem. It has one queue and two input processes, with one logic rule that can be withheld.

**How it differs from the extended paper's experiment:** that experiment's logic error is a wrong parameter (a buffer capacity) inside otherwise correct code. P01's main logic fault is a **missing or wrong rule** (R1), which the existing tests can detect but not localize.

**Status:** definition only. Parameter values are starting points, to be tuned in E0 (see [EXPERIMENTS.md](../../EXPERIMENTS.md)).

> **Isolation note:** this file holds everything, including hidden facts. Before agents run, it gets split into `spec_visible.md`, `docs/` and `hidden/`. Agents only ever see the first two.

---

## 1. System (ground truth)

| Element | Definition |
|---|---|
| Servers | 2 (Server 1 and Server 2) |
| Discipline | FIFO, non-preemptive |
| Capacity | K = 8 customers in the system (waiting plus in service). An arrival that finds 8 balks and is lost |
| Arrivals (input 1) | Non-homogeneous Poisson process with piecewise-constant rate per 30-minute period (Table 1) |
| Service (input 2) | i.i.d. lognormal, mean 1.6 min, coefficient of variation 0.6, same for both servers |
| Horizon | 8-hour day = 16 periods of 30 minutes. Each day starts empty |
| **Overflow rule (R1)** | Server 1 takes the next waiting customer whenever it is free. **Server 2 starts a new job only if, at that moment, at least 3 customers are waiting.** This rule is checked when Server 2 becomes free and whenever a customer joins the queue. Server 2 always finishes a job it has started |

**Table 1: arrival rate per period (customers/min)**

| Period | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Rate | 0.30 | 0.40 | 0.60 | 0.90 | 1.15 | 0.90 | 0.50 | 0.35 | 0.40 | 0.60 | 0.95 | 1.20 | 0.95 | 0.60 | 0.40 | 0.30 |

*Tuned in E0 (2026-11-07):* the first values (0.6–1.1 per min, K = 10) kept Server 2 busy in 98% of periods, so R1 barely mattered. With two daily peaks and K = 8, Server 2 works in about 74% of periods, and about 14% of periods see balking. A 30-day test history gave these figures.

## 2. Outputs per period

| Output | Role |
|---|---|
| **Y₁ = mean time in system of customers who depart during the period** | Primary KPI, continuous. Used for the univariate tests |
| **Y₂ = Server 2 busy fraction** | Second KPI for the joint Rosenblatt test (ordering Y₁ then Y₂). It is directly sensitive to R1 |
| Number balked, queue length at period end | Recorded for logic tests |

## 3. State at each period start (hot start)

The state at each period start is:
- Number waiting
- Each server's status (idle or busy)
- Elapsed service time of each job in service

When service is simulated, a job's remaining time is drawn from the lognormal conditional on the elapsed time. When service is fixed to the trace, the job keeps its recorded service time.

## 4. Data ("history")

The reference simulator generates the history:
- **Size:** 30 days × 16 periods = 480 periods
- **Split:** days 1–15 are repair data, which agents may see results from. Days 16–30 are certification data, which agents never see

Each period records:
- The state at the start of the period
- **Trace, input 1:** arrival times
- **Trace, input 2:** service requirements, in order of service start
- KPI values
- An optional event log of arrivals, balks, service starts and departures

**Subtrace rule:** when service is fixed and arrivals are simulated, the k-th customer to start service uses the k-th recorded service time. If the record runs out, extra times are drawn from the fitted model. Balked customers have no recorded service time.

## 5. Input models (what a modeler would fit)

Input models are fitted on repair data only:
- **Arrivals:** a per-period rate, estimated from counts
- **Service:** a lognormal fitted by maximum likelihood

## 6. Information tiers (what agents can learn)

| Variant | Visible specification | Documents | Customer (hidden facts) |
|---|---|---|---|
| **P01-a** (full spec) | Everything in Sections 1–5, including R1 | n/a | n/a |
| **P01-b** (rule withheld) | Everything except R1 | "The second agent helps out when the desk gets busy." | Knows R1 exactly: threshold 3, when it is checked, and that jobs are finished once started |

P01-a tests raw coding accuracy. P01-b tests whether the system detects the missing rule from data, localizes it and asks the right question.

## 7. Injected faults (for E1)

The last column says what the extended paper's methods would conclude and what we need to add. All signatures are hypotheses to check in E1.

| ID | Fault | Type | Expected signature | Existing methods vs. what we add |
|---|---|---|---|---|
| F1 | Lognormal given mean and SD in place of μ and σ | Sampler (input 2) | Fails when service is simulated, passes when it is fixed | Attribution points to service. Nothing to add beyond linking it to the sampler code |
| F2 | Capacity counts only the queue, not the system | Wrong parameter in logic, like the extended paper's buffer error | Fails in congested periods across all configurations | Logic test flags it. We add localization to the capacity check |
| F3 | R1 ignored, so Server 2 is always available | Missing rule (the withheld rule) | Simulation underestimates Y₁ and overestimates Y₂ when busy. Fails replay | Logic test flags "logic wrong". **We add:** which rule, and asking the customer |
| F4 | R1 checked only when Server 2 frees up, not when customers arrive | Wrong rule, off-path | Subtle, may pass some configurations | May pass the logic test's tolerance. **Tests our localization levels 2 and 3** |
| F5 | Hot start ignored, so every period starts empty | State | Fails most in periods that start congested | Logic test flags it. We add localization to the initialization |
| F6 | Arrival rate frozen at the rate when the last arrival happened | Sampler (input 1) | Fails when arrivals are simulated, near rate changes | Attribution points to arrivals |
| F7 | Arrival rates ×1.2 and service mean ×0.83 together | Offsetting pair | Marginal test passes, but some subsets fail | Subtrace tests catch it, as in the WSC paper's M/M/1 example. Used for the selection claim |
| F8 | KPI counts customers who arrived in the period, not those who departed | Output definition | Fails everywhere, mostly near-uniform shift | Logic test flags it. We add localization to the KPI code |
| F9 | LIFO in place of FIFO | Nearly invisible to the KPIs | Mostly passes | Missed by output tests. Should be caught by our logic invariants |

**Gate trap to check:** for F3 and F4, record whether the practical-significance test passes (as it did for the extended paper's Case 3). If it does, a loop gated on that test alone would certify wrong logic.

## 8. Logic tests (examples for the test engine)

- **Capacity:** the number in the system is always at most K
- **Overflow rule:** Server 2 never starts a job while fewer than 3 customers are waiting
- **Discipline:** service starts in arrival order (FIFO)
- **Conservation:** arrivals = departures + balks + change in number in system
- **Deterministic replay:** with the full trace fixed, the reference and candidate simulators produce identical event logs
- **Full-trace exceedance test (extended paper, Section 3.1):** the share of periods with |y_t,k − ỹ_t,k| > ε_k is at most γ_k. Starting values ε₁ = 0.5 min, ε₂ = 0.05, γ = 0.05, to be tuned in E0
