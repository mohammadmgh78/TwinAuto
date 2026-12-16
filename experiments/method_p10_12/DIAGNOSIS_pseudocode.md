# Finding the faulty part of a candidate simulator (general; draft for polishing, 2026-12-07)

## 1. The system, in general terms

- **Entities** flow through the system (customers, orders, parts, patients). They have attributes.
- **Resources** are what entities need (servers, machines, staff, vehicles). They have a status (free, busy, away).
- **State** psi(t): where every entity and resource is and what it is doing; the queues; the **clocks** that are
  running (time left on an activity, a patience, a timer); and the **history** a rule may read (counts and times of
  past events).
- **Event** e = (type, time tau, participants P, effect Delta): something happens at tau to the entities and
  resources in P, and changes the state by Delta.
- An event comes about in one of three ways:

| Kind | Why it happens | Example | Its time is set by |
|---|---|---|---|
| exogenous | an input brings it | an arrival | the recorded input |
| timed | a clock started earlier runs out | an activity ends, a customer's patience runs out, a timer fires | clock start + duration |
| conditional | a rule over the state says it fires | a start, a routing, a release, a break | the moment the rule's condition becomes true |

- A **conditional event** is governed by a rule with two parts:
  - **trigger**: in which states the event fires (whether, and so when);
  - **selection**: which entities and which resources take part.
- **Informing variables** x(e): the state quantities a rule may read (numbers waiting, waits, statuses, times since
  past events, counts in the history).

So every event has four things that can be wrong, each owned by one part of the model:

| What is wrong | Part of the model responsible |
|---|---|
| it happens or not (**trigger**) | the rule's condition |
| who takes part (**selection**) | the rule's choice of entities / resources |
| when (**time**) | for a timed event: its clock (start, duration, pause/reset); for a conditional event: the point at which the condition becomes true (a threshold) |
| the state afterwards (**effect**) | the update the event makes |

## 1b. Locating the source of a difference (the principle)

In one step the model computes the next events and state through a chain of logic parts, each reading the outputs
of the ones before it, like gates in a circuit:

```
real state + recorded random inputs
   -> clocks: which activities / timers end now            (timed events)
   -> availability: which resources are free, which entities wait, which entity may use which resource
   -> trigger rules: does an event of type c fire now
   -> selection rules: which entities and resources take part
   -> effects: the state after the events (positions, statuses, new clocks with their recorded durations, history)
   -> next events and next state
```

The random inputs (arrival times, attributes, durations, patience) are the recorded ones, so they cannot be the
source. The state at the start of the step is the real one, so an earlier error cannot be the source either. What is
left is the logic of this step, and the source is:

> **the first part, in this order, whose inputs agree with the real system and whose output does not.**

Every part after it may differ too, but only because it reads a wrong value; it is not blamed.

```
procedure LOCATE_SOURCE(model, step k):
    for each part q of the chain, in causal order:
        inputs  := what q reads, as the model has it at this point
        output  := what q produces in the model
        real    := what q produces in the real system         # observed in the record: the real events at t_k
                                                              # and the real state between and after them
        if inputs == real inputs of q and output != real:  return q        # the source
        if inputs != real inputs of q:                    (cannot happen: an earlier part would have been returned)
    return none
```

When the output of a part is not visible in the record (for example the model's set of free resources between two
events at the same instant), two ways remain:

```
    (a) read it from the model: the simulator exposes each part as a function of the state
        (free resources, eligible entities, fire?, which?), and the test calls it on the real state;
    (b) patch: replace part q by the real behaviour (force the real outcome of q) and run the step again;
        if the difference disappears, q is the source. Try the parts in causal order; the first patch that
        removes the difference names the source.
```

Once the source is a rule (trigger or selection), the cause inside it is found over all steps, not one:

```
procedure LOCATE_IN_RULE(rule q):
    D := every point at which q was evaluated, with its informing variables x, the real outcome y, the model outcome y_hat
    the rule is wrong exactly on {y != y_hat}
    describe that set by a few informing variables (a table or a shallow tree of the indicator y != y_hat on x)
       one variable, a shifted boundary          -> wrong constant          (P4: aged at 30.33 instead of 30)
       a region the model treats as another one  -> missing / wrong condition (P1: no 5-minute branch)
       disagreement spread over the whole space  -> a different mechanism   (B on P3: breaks by coin flip)
```

## 2. Data

The real trajectory: instants t_1 < t_2 < ...; at each, the set of real events, and the real state just before it.
The recorded inputs U: exogenous events with their attributes, and the realized durations of every clock.

## 3. One step: compare, in causal order, and blame the first difference

```
procedure CHECK_STEP(model, k):
    psi := real state just before t_k
    run the model from psi with the recorded inputs U          # nothing random: every input is the real one
    R := real events at t_k;   M := model events at t_k

    # 1. exogenous events: brought by the inputs, so they must match
    if exogenous(M) != exogenous(R):                return {INPUT USE}

    # 2. timed events: clocks run out; they decide what is available for the rules
    for each timed event e in R xor M (by type and participants):
        return {TIME(e.type)}                      # the clock was started wrongly, has the wrong duration, or
                                                   # was not paused / reset as in reality

    # 3. conditional events: the rules read the state left by steps 1-2
    blame := {}
    for each conditional event type c:
        pair the real and model events of type c by their participants
        for each real event e of type c with no model event of the same type at t_k with the same participants:
            if some model event of type c at t_k takes part of e's participants:
                blame += SELECTION(c, which role differs: entity or resource)
            else:
                blame += WHEN(c, e)                # see below: trigger or time
        for each model event of type c at t_k with no real counterpart (and not paired above):
            blame += WHEN(c, it)
    if blame not empty: return blame

    # 4. between t_k and the next real instant t_{k+1}: the model must do nothing
    if the model has an event before t_{k+1}:
        e := its first such event
        return {TIME(e.type)} if e is timed, else {WHEN(e.type, e)}

    # 5. the state just before t_{k+1}
    for each part v of the state (positions, statuses, queues, clocks, history):
        if model value of v != real value of v:
            return {TIME(...)} if v is a clock, else {EFFECT(the event type that last wrote v)}
    return {}


procedure WHEN(c, e):                              # trigger or time, for a conditional event
    run the model on from the same real state, with the same inputs, up to a horizon H
    if the same event (type c, same participants) happens at another time:  return TIME(c)     # right rule,
                                                                                                # wrong threshold
    else:                                                                    return TRIGGER(c)  # something else
                                                                                                # happens instead
```

**Why this order.** Inside one instant, cause runs from inputs to clocks to rules to the new state: an arrival or
an end of activity makes entities and resources available, the rules read that, and the state afterwards is the
result of all of it. A difference early in the chain makes everything after it differ, so only the first one is
blamed.

**Why WHEN runs on.** At the real event alone, "the model did not fire" cannot be told apart from "the model fires,
but later". Running on separates a wrong condition (TRIGGER: something else happens, for example the entity leaves
first) from a wrong threshold (TIME: the same event, later or earlier).

## 4. All steps: a rate per part

```
procedure REPLAY(model, records):
    for every record and every step k:  blame_k := CHECK_STEP(model, k)
    for each part p in {INPUT USE, TIME(type), TRIGGER(c), SELECTION(c, role), EFFECT(type)}:
        n_p := the cases in which p could go wrong
               # TRIGGER(c): the decision points of c = instants at which c's precondition holds, including the
               #             ones where in reality it did not fire (the real system waited until the next instant)
               # SELECTION(c): the real events of type c with more than one possible choice
               # TIME, EFFECT, INPUT USE: the steps
        m_p := the steps that blame p
        rate_p := 1 - m_p / n_p;   examples_p := a few blamed steps (state, real event, model event)
```

## 5. Inside a part: which informing variables

```
procedure LOCATE(c):                               # for TRIGGER(c) and SELECTION(c)
    D := the decision points of c, each with its informing variables x, the real outcome y, the model outcome y_hat
    the rule differs exactly at the points with y != y_hat
    find the few informing variables that best predict y               # e.g. the pair whose cells predict y
                                                                       # best, fitted on half the days and
                                                                       # checked on the other half
    report: where y != y_hat in terms of those variables (a table)

for TIME(type):    compare, for the blamed events, the clock's start event and its duration with the real ones:
                   wrong start, wrong duration, or a pause / reset that did not happen
for EFFECT(type):  report the state variable that differs and the event that last wrote it
```

## 6. The stage decision

```
procedure STAGE_1(model, records, rho):
    rates := REPLAY(model, records)
    if every rate_p >= rho: pass to stage 2
    for each part p with rate_p < rho:
        send rate_p, examples_p and LOCATE(p) to the agents, who fix that part
        if p is a TRIGGER or SELECTION that the agents cannot bring to rho:
            surrogate: a simple classifier of y on x, fitted to the real outcomes (logistic, then a shallow tree),
            accepted if it agrees with rho of the real outcomes on held-out days; it replaces that rule only
```

## 7. How this maps onto P1-P5 and onto the code now

| General | In P1-P5 | Label in `replay.py` |
|---|---|---|
| exogenous event | arrival | (not checked: arrivals are applied from the record) |
| timed event | end of service, end of patience | `timing`, `abandonment` |
| conditional event | a server starts a job | |
| TRIGGER(start) | start or wait | `C1` |
| SELECTION(start, entity) | which job | `C2` |
| SELECTION(start, resource) | which server | `C3` |
| clock values in the state | remaining service time | `timing` |
| EFFECT | queues, who holds which job | `bookkeeping` |

Where the code differs from this procedure:

1. No WHEN: a missed or extra start is always `C1` (TRIGGER), never TIME. A wrong threshold is counted as a wrong
   trigger.
2. The state check compares queues and servers (and remaining service); the history is not compared.
3. LOCATE exists as the decision tables (arm A); arm S gets no tables and fits a surrogate as soon as a rate is
   below rho, without the agents trying first.
4. Exogenous events are taken from the record, not checked.
