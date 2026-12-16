I re-read `from_test/round7.md` and checked each item against the data and your documents. I have not changed the description this time. The items it lists don't point to a change I can justify. I know that means the report will keep listing them, and I'd rather not write text just to clear the report.

- **Congestion gap (y4 ≥ 2: 11.8% model vs 18.8% data).** The report's candidates were burstiness and rule 4's scope. Both are now tested. Burstiness is refuted: variance/mean is 1.023 on 5-minute blocks and 1.022 on 30-minute periods. Rule 4's scope cannot be tested, because the 15 days contain no case of a call arriving while Agent 3 is in its window with 1–3 waiting. The within-period rate check also passes (p = 0.92). So the arrival model matches the data on every test I can run. The remaining gap is probably in the service fit or the simulation code, and I can't read either.
- **10-minute window source.** The report wants the source in the description. The builder's text must carry no evidence, so the source belongs in my spec, which already has the data bound (9.45, 10.03]. The report's 8.5–18.5 bound comes from two examples.
- **Driver clock across periods.** The description already states the clock. Checking it needs the builder's driver code.
- **Provenance of `params.json`.** This is a note on where the file came from, not a description item.

The changes that could actually move the report are yours to decide:
1. **The 10-minute window value.** I can use 10, or any value in (9.45, 10.03], or the source you give me.
2. **The per-period arrival rates.** I changed these in round 6 under your standing note. Restoring one constant rate would reverse it.
3. **Access to the builder's `params.json` and driver code.** That is where the tail gap and the clock check would be settled.

The builder's Changes subsection stays `None`, and the logic is unchanged. Details are in `spec/round9.md`, with the log and conversation updated.

DESCRIPTION READY: round 9 (no change; decisions outstanding)