A warehouse fulfils customer orders with two pickers (Picker 1 and Picker 2, servers 1 and 2) and one packer (server 3). Every order has a size: the number of items in it.

- Orders arrive according to a **Poisson process**. The day is split into 16 half-hour periods, with its own arrival rate in each period. Use a Poisson process with a separate rate per period when you fit it. Use the empirical distribution of the recorded order sizes.
- Orders wait in one queue for picking, first come, first served. **A picker who is free starts the order that has waited longest as soon as there is one.**
- A picker does not start a new order while 4 or more orders are waiting in the pack queue (not counting the order being packed).
- A picked order goes to the pack queue, where the packer packs orders first come, first served.
- Whenever something happens (an order arrives, or a pick or a pack ends), the free workers are offered orders in the order Picker 1, Picker 2, packer, again and again until nobody else can start.
- **Pick times are lognormal: fit one lognormal distribution to all pick times.** **Pack times are exponential.**
- There is no limit on the number of orders waiting for picking. Picking and packing are not interrupted.
