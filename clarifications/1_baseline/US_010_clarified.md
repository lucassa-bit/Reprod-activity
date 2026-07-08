The write needs your approval. The clarification dialogue is the deliverable, so here it is directly:

---

I've loaded US_010, the project constitution, and the spec template. There's no `.specify/scripts/` or `.specify/extensions.yml` in this project, so I'm treating the input file as the active spec (`FEATURE_SPEC = inputs\1_baseline\US_010.md`) and skipping the script/hook steps.

**The spec under review:**
> *"As a Zooniverse admin, I want to calculate the reliability weight of a volunteer's classification based on their experience level."*

Per the constitution, I act as a rigorous technical auditor — exposing gaps without inventing solutions. The story is critically underspecified across the highest-impact categories: the **definition of "experience level"** (the only stated input, unmeasurable as written), the **definition/scale of "reliability weight"** (the output, range, and unit), the **mapping function** from experience to weight, the **unit of calculation** (per-classification vs. per-volunteer), and **edge-case policy** + definition of done. I'll ask up to 5, one at a time, enumerating interpretations as options rather than recommending one.

---

**Question 1 of up to 5 — Domain & Data Model (definition of "experience level")**

"Experience level" is the *only* declared input, yet names no measurable quantity. Each interpretation implies a different data source, formula, and acceptance test. `[NEEDS CLARIFICATION: "experience level" is undefined — could derive from classification volume, account tenure, demonstrated accuracy, an explicit tier, or a blend]`

How is a volunteer's "experience level" determined?

| Option | Description |
|--------|-------------|
| A | **Classification volume** — total classifications submitted |
| B | **Account tenure** — time active since joining |
| C | **Demonstrated accuracy** — agreement against gold-standard/known-answer subjects |
| D | **Explicit tier/badge** — discrete platform-assigned level (novice/intermediate/expert) |
| E | **A composite** — blend of two or more of the above |
| Short | Provide a different short answer (≤5 words) |

Reply with the option letter, a combination, or your own short answer.

---

*Remaining queued audit areas (deferred — harness runs non-interactively, so only Q1 is emitted): definition & scale of "reliability weight" (0–1 factor vs. multiplier vs. tier); the mapping function (linear/banded/logarithmic/monotonic); the unit of calculation (per-classification vs. per-volunteer; on-demand vs. batch); edge cases (zero-experience default, decay/inactivity, weight cap); and a measurable definition of done.*

**Downstream rework risk:** the four deferred high-impact areas remain **Outstanding** and should be resolved before `/speckit.plan`.

---

**Completion Report**
- **Questions asked & answered:** 1 emitted (Q1); 4 areas deferred (non-interactive harness, matching the US_008/US_009 baseline pattern).
- **Target spec file:** `clarifications\1_baseline\US_010_clarified.md` — **write needs your approval** (same as US_009).
- **Coverage summary:**

| Category | Status |
|---|---|
| Functional Scope & Behavior | Partial — asked/queued |
| Domain & Data Model | **Asked (Q1)** |
| Completion Signals | Deferred |
| Edge Cases & Failure Handling | Deferred |
| NFRs / Integration / Constraints | Clear-for-this-story (none implied) |

- **Extension hooks:** none (`.specify/extensions.yml` absent) — skipped.

Want me to **retry the write** to `US_010_clarified.md`, or are you capturing the output another way?
