# Event-level localisation and correction of a simulation model (draft, 2026-12-08)

## Assumptions

- The real log is complete: every event is recorded with its time, type and entities. So the real state at any
  moment can be rebuilt, and an event that is absent from the log did not happen.
- The event list (types) and the entities each type involves are known (from experts and the records).
- A model can be wrong in only two places per event type k:
  - the **trigger**: when k fires;
  - the **logic** once it fires:
    - **selection**: which entities it takes;
    - **calculation**: how it updates the state.

## Inputs

```
LOG_train, LOG_test     real logs (disjoint days); LOG_test is used only to judge changes
EVENTS                  event types k, each with its entity roles; one type per actor class when the rules may differ
M                       the model (code), able to start from any state with recorded inputs
```

## Main loop

```
FIX(M):
    for round r = 1, 2, ...:
        T_train, EVID = REPLAY(M, LOG_train)          # table: event type x {trigger, selection, calculation, match}
        T_test, _     = REPLAY(M, LOG_test)
        if every row of T_test has L_k <= eps and no calculation mismatch: break
        for each cell (k, category) of T_train with mismatches, calculation first:
            if category == calculation: M' = PATCH_UPDATE(M, k, EVID[k])
            if category == trigger:     M' = LEARN_TRIGGER(M, k, LOG_train)
            if category == selection:   M' = LEARN_SELECTION(M, k, LOG_train)
            accept M' only if, on LOG_test, its own cell's L_k drops and no other row gets worse
    FREE_RUN_TEST(M)                                  # subtrace test on whole periods: errors that build up
    return M, the tables of every round
```

## REPLAY: one event at a time

```
REPLAY(M, LOG):
    for each real event (E, T, e) in recorded order:
        s     = real state just before T  (with history; recorded inputs from T on)
        s_aft = real state just after the event
        run M from s:
            (E^, T^, e^), s^ = M's first event and its state right after
            T*               = time M fires E for the same entity e (keep running); period end if never (censored)
        dt = T* - T
        case = trigger      if E^ != E or T^ != T
               selection    elif e^ != e
               calculation  elif s^ != s_aft          (field by field; keep the differing fields)
               match        otherwise
        add (k = type of E, case, dt, differing fields, s, s_aft, s^) to EVID
        (the next event starts again from the real state: errors cannot mask or carry over)
    for each event type k:
        lambda_k = mean minutes between real events of type k
        L_k      = mean |dt| + lambda_k * share of trigger or selection cases
    return table of counts and L_k, EVID
```

## Calculation: patch the update

```
PATCH_UPDATE(M, k, EVID):
    for each state field f that differs after k:
        D_f = {(s, event, s_aft[f])} over every real event of type k
        if s_aft[f] is a fixed function of (s, event):         # e.g. the agent who finished is idle
            write it into k's update (code patch from counterexamples, or learned mapping)
    check: the new update reproduces s_aft on every instance of k in LOG_train
```

## Trigger: learn when k fires

```
LEARN_TRIGGER(M, k, LOG):
    rows = []
    for each decision moment t in LOG:                # moments at which the model may fire events (after every event;
                                                      #   in continuous triggers also the end of each quiet interval)
        if the entities of k are available at t:      # an opportunity (e.g. a free agent and a waiting caller)
            x = FEATURES(real state and history at t)
            y = 1 if the real event at t is k, 0 if it is a competing event or nothing   # zeros come from the complete log
            rows += (x, y)                            # competing events of one decision: one multi-class row
    f = classifier on rows (tree; depth by cross-validated log loss on LOG)
    in M: at each decision moment, k fires if f(x) says so
          if x has terms that grow with time (waits), solve for the next threshold crossing and schedule a wake-up
    return M with f as k's trigger

FEATURES(state, history, t):                          # general, not taken from any rule
    per entity class: number waiting, longest wait; free resources; time of day;
    per class and event type: count in the last w minutes, for several w
```

## Selection: learn which entities k takes

```
LEARN_SELECTION(M, k, LOG):
    for each real event of type k with two or more candidates:
        candidates = entities that could take part (from the known roles), each with its features
        label      = the one reality took
    f = choice/ranking model over candidates (or score a short list of rules: oldest, newest, lowest index, ...)
    in M: k takes argmax f
```

## Output per round

- The table (count per event type and case; mean |dt|, censored, lambda, L per row), on train and test.
- For each change: what was learned (tree, patch), its cell before and after, the other rows before and after.
