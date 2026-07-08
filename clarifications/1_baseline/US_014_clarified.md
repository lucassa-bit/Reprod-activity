I now understand the setup. This is the **Requirements Quality Clarification Study**. There's no `{SCRIPT}` or `.specify/extensions.yml` at the project root, so I'm treating the provided file as `FEATURE_SPEC` (`inputs\1_baseline\US_014.md`) with `FEATURE_DIR = inputs\1_baseline`, and skipping hook dispatch silently. Constitution loaded — my role is to act as a rigorous technical auditor and expose gaps, not invent solutions.

**Spec under review:**
> "As a Zooniverse admin, I want to know when Zoonibot should comment on a subject."

I ran a structured ambiguity scan. This story is severely underspecified: the **trigger condition** ("when"), the **nature/content of the comment**, the **placement/audience**, **frequency/rate-limiting**, and **success criteria** are all Missing or Partial. The single highest-impact gap is the *trigger* — it drives the detection logic, the data model, and every acceptance test. Here is the first of up to 5 questions.

---

**Question 1 of up to 5 — Trigger condition / decision basis** *(Functional Scope, Domain & Data Model)*

[NEEDS CLARIFICATION: the word "when" defines no trigger — the system cannot determine *when* Zoonibot should comment without an explicit, observable signal, so the core decision logic and acceptance tests are unspecifiable.]

The story says the admin wants to know *when* Zoonibot should comment on a subject, but provides **no condition** that defines that moment. This is the highest-impact ambiguity and must be resolved before anything downstream.

**Recommended:** Option A — A subject **lifecycle/state event** (e.g., a subject being retired after reaching its classification count) is the most deterministic, observable, and testable trigger, and matches the common pattern of bots that post when a subject reaches a notable, well-defined state.

| Option | Description |
|--------|-------------|
| A | **Subject lifecycle event** — e.g., subject retired/completed after reaching N classifications, or a defined state change |
| B | **Volunteer interaction** — a volunteer @mentions/tags Zoonibot, asks a question, or applies a specific hashtag on the subject |
| C | **Content/quality signal** — subject flagged as anomalous, disputed, low-agreement, or high-interest by consensus among classifiers |
| D | **Manual/admin-initiated or scheduled** — no automated trigger; an admin or schedule decides |
| Short | Provide a different short answer (≤5 words) |

You can reply with the option letter (e.g., "A"), accept the recommendation by saying "yes" or "recommended", or provide your own short answer.
