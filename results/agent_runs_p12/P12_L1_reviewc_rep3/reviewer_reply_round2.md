I wrote `reports/round2.md`. The verdict is **PROBLEMS FOUND**.

The round-2 model adds a 6-minute release rule, which fixes the averages I could check, but it releases a waiting order at the next arrival of any other order. The real data do not show that. Real pick starts follow each order's own arrival plus 6.00 minutes. For example, day 1 order 1 (arrival 3.06) starts at 9.06, even though order 2 arrived at 6.27 while a picker was free. The model would start it at 6.27.

The quantitative evidence:
- Real outputs have y1 exactly 6.0 in 47 of 240 periods (about 20%).
- Round-2 model outputs have it in 112 of 2400 periods (about 5%).

The report asks the collector to check every real start against arrival + 6.0 across all 15 days, and to explain the exceptions. Those are zero-wait starts such as day 1 order 9, and early starts such as day 3 order 7 at 3.5 minutes.

I did not re-read `fit.py` this round. `params.json` is unchanged from round 1. The y2 and y4 comparisons are from the periods I read, not full averages.