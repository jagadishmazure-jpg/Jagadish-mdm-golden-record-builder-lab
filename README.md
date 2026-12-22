    # Jagadish-mdm-golden-record-builder-lab

    **Golden Record Builder** — By Aventure Cloud.

    Four NorthHarvest systems describe the same customer four different ways. This lab cleanses each value (suffixes, case, phone digits, street abbreviations, date formats), rejects values that cannot be valid, then harmonizes field by field by source priority into one golden record with per-field provenance and the losing alternatives kept for audit.

    Fictional company throughout: **NorthHarvest** (invented food-distribution
    business). All data is synthetic and offline. Standard library only,
    no network, no keys, no vendor product is used or named.

    ## Run it

    ```bash
    python3 scripts/demo.py        # worked example, exits 0
    python3 scripts/eval_gate.py   # weakest-link eval gate, exit 0 = PASS
    python3 -m pytest -q           # test suite (or: uv run --with pytest python -m pytest -q)
    ```

    ## How it works

    1. `goldenrec/core.py` — cleansers per field, `cleanse_record()`, `build_golden()`.
2. Invalid values (bad email, short phone) are rejected, never silently kept or repaired.
3. Source priority erp > crm > support > web; unknown sources rank last.
4. Confidence blends field completeness with cross-source agreement.

    ## Eval gate — weakest link

    `scripts/eval_gate.py` scores several dimensions and takes the
    **minimum** as the overall score. An average would let one broken
    dimension hide behind four good ones; master-data quality does not
    work that way in production either, so the gate does not allow it here.

    ## Honest limits

    - Priority order is a fixed teaching rule; real survivorship is per-attribute (see the survivorship lab).
- Date parsing tries a fixed format list and is day-first for slash dates; ambiguous dates are a known real-world trap.

    - Nothing here is deployed, connected to a real source system, or
      measured on real data. Numbers prove this lab's own behaviour only.
    - Rules and thresholds are hand-set teaching values, not tuned
      production parameters. A real programme would calibrate them on
      labelled data with data stewards in the loop.
