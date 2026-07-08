# ⚠️ IMPORTANT NOTICE — COURSEWORK COPY / PLEASE DISREGARD

> **This repository is a copied working snapshot created exclusively for an assignment in a university course.**
>
> It is **not the official or canonical repository** of the research project, and it must not be treated as the final replication package, an archival research artifact, or an official publication resource.
>
> The related manuscript is **currently under submission and has not yet been accepted or published**. Consequently, the materials available here may be incomplete, outdated, provisional, or inconsistent with the final submitted version.
>
> **Please disregard this repository for purposes of citation, peer review, research evaluation, replication, comparison, authorship attribution, or reuse.**
>
> The presence of files, results, scripts, datasets, or documentation in this repository does not indicate that they represent the final version of the study. This repository exists solely to document coursework activities conducted as part of a university discipline.

---


## 1. Overview

We investigate the **cognitive and technical boundaries of automated clarification**:
when a Spec-Driven Development agent (Spec-Kit's `/speckit.clarify`, running on
Claude) is asked to audit a User Story, *which* gaps does it detect, and *how does
its behavior change as the linguistic quality of the input degrades or shifts?*

Every clarifying question the agent raises is anchored by an explicit
`[NEEDS CLARIFICATION: ...]` tag, which makes the agent's output machine-mineable
for quantitative analysis (see [`tools/generate_data.py`](tools/generate_data.py)).

### Experimental design

User Stories are organized into **four treatment blocks**, each isolating a
different linguistic dimension of requirement quality:

| Block | Folder | Linguistic dimension under test |
|-------|--------|----------------------------------|
| Baseline | `inputs/1_baseline/` | Well-formed "As a… I want… so that…" stories |
| Syntactic | `inputs/2_sintatics/` | Structural / form degradation |
| Semantic | `inputs/3_semantics/` | Meaning, ambiguity, vague terms |
| Pragmatic | `inputs/4_pragmatics/` | Context, intent, and goal framing |

Each story is processed independently by the agent, and the resulting
clarification reports are scored by two independent specialists and
reconciled into a final ground-truth dataset.

---

## 2. Repository structure

```
experimento-icse/
├── inputs/                     # User Stories (.md), one per file, grouped by block
│   ├── 1_baseline/
│   ├── 2_sintatics/
│   ├── 3_semantics/
│   └── 4_pragmatics/
├── clarifications/             # Raw AI clarification reports (mirrors inputs/ layout)
├── run_project.py              # Driver: runs /speckit.clarify over a block of inputs
├── tools/                      # Data mining & statistical analysis scripts
│   ├── generate_data.py        #   → mines [NEEDS CLARIFICATION] tags → clarification-density spreadsheet
│   ├── generate_data_2.py      #   → builds blind audit template + answer key (per-instance)
│   ├── generate_data_3.py      #   → builds blocks audit template + operational consolidation
│   ├── calculate-kappa.py      #   → Cohen's Kappa + consensus / senior-adjudication workbooks
│   └── consolidate-final-result.py  # → merges consensus + adjudication → final qualitative dataset
├── evaluation/                 # Expert (inter-rater) evaluation artifacts
│   ├── audit-specialists/      #   audit1.xlsx, audit2.xlsx (independent rater workbooks)
│   ├── consensus/              #   consensus.xlsx
│   ├── consensus.xlsx
│   └── auditory.xlsx
├── results/                    # Consolidated datasets
│   ├── experimental_consolidated.xlsx
│   ├── consolidated_operational_experiment.xlsx
│   └── qualitative_dataset.xlsx
├── .specify/                   # Spec-Kit project config (constitution, spec template)
│   ├── memory/constitution.md  #   the auditor "constitution" governing agent behavior
│   └── templates/spec-template.md
├── .claude/commands/           # speckit.clarify command definition
└── spec-kit/                   # Vendored Spec-Kit toolkit (third-party dependency)
```

---

## 3. Methodology / pipeline

The study runs in four stages.

### Stage 1 — Generate clarifications
[`run_project.py`](run_project.py) iterates over every `.md` story in the selected
block and invokes the agent:

```python
claude "/speckit.clarify inputs/<block>/US_XXX.md"
```

The agent acts as a rigorous technical auditor (its behavior is governed by
[`.specify/memory/constitution.md`](.specify/memory/constitution.md)) and writes a
report to `clarifications/<block>/US_XXX_clarified.md`. Select the block to run by
editing the `CURRENT_BLOCK` variable at the bottom of the script.

### Stage 2 — Mine quantitative metrics
[`tools/generate_data.py`](tools/generate_data.py) parses every clarification
report, counts `[NEEDS CLARIFICATION]` tags and word counts, and produces a
two-sheet spreadsheet with per-story granular data and per-block aggregates
(**clarification density**, the study's primary quantitative metric).

### Stage 3 — Expert evaluation & inter-rater reliability
Two specialists independently classify each AI clarification question
(`evaluation/audit-specialists/audit1.xlsx`, `audit2.xlsx`) along two axes:

- **Expert Evaluation** — Classical Normative Scope vs. Extended Scope (New AI Dimension)
- **Protocol Anchor Criteria** — e.g. *Missing Structure, Multiple Interpretations,
  Missing Essential Info, No Acceptance Test, Internal Contradiction,
  Limits & Formats, Exception Handling, Consistency Rules*

[`tools/calculate-kappa.py`](tools/calculate-kappa.py) computes **Cohen's Kappa**
inter-rater agreement, exports a *consensus* workbook (instances both raters agree
on) and a *senior adjudication* notebook (divergences requiring tie-breaking).

### Stage 4 — Consolidate the ground-truth dataset
[`tools/consolidate-final-result.py`](tools/consolidate-final-result.py) merges peer
consensus with senior-adjudicated decisions into the final qualitative dataset used
for analysis and reporting (`results/qualitative_dataset.xlsx`).

---

## 4. Requirements

- **Python 3.9+** with:
  ```bash
  pip install pandas openpyxl
  ```
- **Claude Code CLI** (`claude`) available on your `PATH` — required only to
  *regenerate* clarifications in Stage 1. The provided `clarifications/` outputs let
  you reproduce Stages 2–4 without re-running the agent.

---

## 5. Reproducing the study

```bash
# (Optional) Stage 1 — regenerate AI clarifications for a block.
# Edit CURRENT_BLOCK in run_project.py first, then:
python run_project.py

# Stage 2 — mine clarification-density metrics
python tools/generate_data.py

# Stage 3 — inter-rater reliability (Cohen's Kappa) + consensus/adjudication books
python tools/calculate-kappa.py

# Stage 4 — build the final consolidated ground-truth dataset
python tools/consolidate-final-result.py
```

> **Note:** the analysis scripts expect to be run from the repository root so the
> relative paths (`inputs/`, `clarifications/`, `evaluation/`) resolve correctly.

---

## 6. Results

Pre-computed artifacts are provided in `results/`:

- **`experimental_consolidated.xlsx`** — consolidated experimental dataset (per-story / per-block clarification metrics).
- **`consolidated_operational_experiment.xlsx`** — operational consolidation across blocks.
- **`qualitative_dataset.xlsx`** — final ground-truth qualitative dataset from the expert evaluation.

---

## 7. Notes on third-party code

The `spec-kit/` directory is a vendored copy of
[GitHub Spec-Kit](https://github.com/github/spec-kit) and retains its original
license (see `spec-kit/LICENSE`). It is included for reproducibility of the
`/speckit.clarify` workflow; the experimental contribution of this repository is the
study design, inputs, evaluation protocol, and analysis under the directories
listed in §2.

---
