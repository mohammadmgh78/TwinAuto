# Figures of the test, round by round

Written by `experiments/method_p10_12/common/plot_process.py` from the full reports of our test
(`C:/TwinAutoRuns/<P>_test/reports/<run>_round<k>/report.json`). Arm A (validation as feedback) saw
these reports in its loop; arm B (LLM review) was scored with the same test afterwards, and its reviewer
never saw them. `heldout.png` is the final model of the run on the held-out days.

Each round figure: 1 step replay by component; 2-3 decision tables of the components with mismatches
(best pair of quantities, chosen out of sample; or one quantity at a time); 4 subtrace-conditional W per
subset and output against the 95% point of the calibrated null; 5 importance shares; 6 input streams.

## P1: call centre (`P1_call_centre/`)

34 round figures and `overview.png`.

Outputs:

- `y1`: mean wait (minutes, from the call to the start of service) of the **Premium** customers who **start** service in the period (also those who start at once, with wait 0), or NaN if none start
- `y2`: the same, for the **Standard** customers
- `y3`: of the **Premium** customers who leave the queue in the period (start service or hang up), the share who **hung up**, or NaN if none leave it
- `y4`: the same, for the **Standard** customers

## P2: help desk (`P2_help_desk/`)

20 round figures and `overview.png`.

Outputs:

- `y1`: mean wait (minutes, from the call to the start of service) of the calls that **start** service in the period (also those that start at once, with wait 0), or NaN if none start
- `y2`: of the calls that start service in the period, the share started by **Agent 3**, or NaN if none start
- `y3`: of the calls that start service in the period, the share that waited **more than 2 minutes**, or NaN if none start
- `y4`: the time-average number of callers waiting (not in service) during the period

## P3: repair shop (`P3_repair_shop/`)

22 round figures and `overview.png`.

Outputs:

- `y1`: mean wait (minutes, arrival to start of repair) of the jobs that **start** repair in the period (also those that start at once, with wait 0), or NaN if none start
- `y2`: of the jobs that start repair in the period, the share started by **Technician 3**, or NaN if none start
- `y3`: of the jobs that start repair in the period, the share that waited **more than 15 minutes**, or NaN if none start
- `y4`: the time-average number of jobs waiting (not in repair) during the period

## P4: clinic (`P4_clinic/`)

47 round figures and `overview.png`.

Outputs:

- `y1`: mean wait for a doctor (minutes, from joining the doctor queue to the start of the consultation) of the patients who **start** a consultation in the period, or NaN if none start
- `y2`: the same, for the **routine** patients only, or NaN if none start
- `y3`: of the patients who start a consultation in the period, the share that waited for a doctor **more than 30 minutes**, or NaN if none start
- `y4`: the time-average number of patients waiting for a doctor (in the doctor queue) during the period

## P5: warehouse (`P5_warehouse/`)

31 round figures and `overview.png`.

Outputs:

- `y1`: mean wait for picking (minutes, arrival to start of picking) of the orders that **start** picking in the period, or NaN if none start
- `y2`: mean time from arrival to the end of packing of the orders whose packing **ends** in the period, or NaN if none
- `y3`: of the orders that start picking in the period, the share that waited **more than 10 minutes**, or NaN if none start
- `y4`: the time-average number of orders waiting to be picked (in `queue`) during the period
