A walk-in clinic has a triage nurse and two doctors. In the data the nurse is server 1 and the doctors are servers 2 and 3 (Doctor 2 and Doctor 3).

- **Patients arrive one at a time, according to a Poisson process.** The day is split into 16 half-hour periods, with its own arrival rate in each period. Use a Poisson process with a separate rate per period when you fit it.
- Each patient is either urgent or routine (in the data: `cls` = `U` or `R`), at random with a fixed probability (fit it as the share of urgent patients).
- Every patient first sees the triage nurse. The nurse sees patients first come, first served. Triage times are lognormal.
- After triage the patient waits for a doctor. **Doctors always see urgent patients first: a routine patient is seen only when no urgent patient is waiting for a doctor.** Among patients of the same urgency, the one who has waited longest for a doctor is seen first.
- Whenever something happens (a patient arrives, or a triage or a consultation ends), the free staff are offered patients in the order nurse, Doctor 2, Doctor 3.
- Consultation times are lognormal: **fit one lognormal distribution to all consultations, the same for urgent and routine patients.**
- Nobody leaves without being seen, and there is no limit on the number waiting. Triage and consultations are not interrupted.
