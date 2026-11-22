I changed one rule: Server 2 now starts when at least **3** customers are waiting, down from 5. Everything else is the same as round 1.

**What changed**
- **Rule:** the System description says Server 2 starts the customer at the head of the queue only if it is idle and **at least 5 customers are waiting** (`CLAUDE.md` line 49). I changed this to **at least 3 waiting**. The count is still taken the same way: it includes the customer Server 2 would take, excludes customers in service, and is made after Server 1 has taken its customer.
- **Feedback lines that led to it:** `feedback/round1.md` line 14 shows Server 2 (L4) as the only part of the logic with mismatches, 892 of them. The L4 table (lines 50–56) shows the real Server 2 never starts with 0–2 waiting (0 of 5,354 decisions), but starts every time with 3 waiting (739 of 739) and with 4 (153 of 153). The model stayed idle in all of those, which accounts for exactly 739 + 153 = 892. The examples on lines 62–64 show the same thing.
- **Code:** `S2_THRESHOLD` in `sim/simulator.py` went from 5 to 3.

**What I left alone**
- **When Server 2 checks:** it still checks only when it finishes a service or a customer joins. The feedback shows nothing wrong with this.
- **Admission, Server 1, queue discipline, timing and state bookkeeping:** all had 0 mismatches, so I didn't touch them.
- **Input models:** still Poisson arrivals with one rate per period and a lognormal service time; `fit.py` and `params.json` are unchanged. The input-model test failures are blamed mostly on the logic (importance shares 0.93 for `y1` and 0.89 for `y2`, lines 87–88). They also fit the change: the model ran Server 2 too little, which explains the Mean PIT above 0.5 for `y2` and below 0.5 for `y1`. So the feedback gives no separate reason to change the inputs.

**Re-reading `CLAUDE.md`:** the System description on disk is word for word the one I built against in round 1, including line 49 ("at least 5 customers are waiting in the queue") and lines 62–66 (the input models). It didn't require any changes; the only change is the one the feedback supports.

**Debug check:** I ran a made-up scenario with Server 1 busy the whole time. Server 2 stayed idle with 1–2 waiting and started when the third customer joined. When it finished a service with 3 waiting it started the next one, and with 2 waiting it stayed idle.

**Files read since my previous message:** `feedback/round1.md`, `CLAUDE.md`.

READY FOR REVIEW
Changed one rule: Server 2 now starts when at least 3 customers are waiting instead of 5, based on the round 1 Server 2 (L4) table. All other logic and the input models are unchanged.