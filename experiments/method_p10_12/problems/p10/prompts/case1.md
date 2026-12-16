A small repair shop has three technicians (Technician 1, Technician 2 and Technician 3) and one queue of repair jobs. Every job is of type A, B or C.

- Jobs arrive according to a **Poisson process**. The day is split into 16 half-hour periods, with its own arrival rate in each period. Use a Poisson process with a separate rate per period when you fit it. The type of each job is random, with fixed probabilities (fit them as the shares of the types).
- Technician 1 repairs types A and C. Technician 2 repairs types B and C. Technician 3 repairs all three types.
- Type C jobs are urgent. A technician who becomes free takes, among the waiting jobs it can repair, the type-C job that has waited longest; if there is none, the job that has waited longest.
- Whenever something happens (a job arrives or a repair finishes), the free technicians are offered work in the order Technician 1, Technician 2, Technician 3. So Technician 3 takes a job only when no free specialist can take it.
- **The technicians work continuously through the day; there are no breaks.**
- There is no limit on the number of jobs waiting. Repairs are not interrupted.
- Repair times depend on the type of job: **a lognormal distribution per job type, the same for every technician.** Fit one lognormal per job type to all repairs of that type.
