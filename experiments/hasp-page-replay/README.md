# How much paper does one page cost?

Run from the repository root with Python 3.11 and the standard library.

```bash
python experiments/hasp-page-replay/page_replay.py
```

The experiment models the one-page backspace on resuming interrupted output described in the [HASP II Operator's Guide, p. 55](https://bitsavers.trailing-edge.com/pdf/ibm/370/hasp/GC27-6993-0_HASP_II_Version_4_Operators_Guide_Mar73.pdf#page=65). All record counts and form layouts are synthetic.

A single data set has 12 numbered records, one line each. Stop just after printing record 10. Records 11 and 12 will be new output in every case. Compare how many **already printed** records the new printer receives again.

- With a six-line limit and program skips after 4 and 8, replay starts at 9.
- Change only the limit to zero. The whole data set counts as a page, so replay starts at 1.
- Remove the program skips and restore the six-line limit. The model inserts a skip after 6, so replay starts at 7.

The model assumes every completed line is legible and a skip takes effect before the next record. It handles a recent program skip or wholly automatic pagination, leaving ambiguous mixtures of old program skips and later automatic overflow out of scope. It omits overprinting, multiple copies, buffered lines in flight, physical paper damage, and recovery after a system crash. The count measures repeated records, not wasted sheets or observed installation costs.

Read [the case study](../../docs/io/when-one-page-meant-a-whole-data-set.md) for the distinction between printer status, interrupting output, and restarting a unit of work.
