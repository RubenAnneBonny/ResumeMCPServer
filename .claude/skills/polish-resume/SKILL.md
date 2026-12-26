---
name: polish-resume
description: Quickly adapt an EXISTING good resume in output/ to a similar job the user names, instead of running the full tailoring loop. The user points at a specific resume and gives a new job description; you do ONE inline self-review (still fits? what's missing, what's now unnecessary, better keywords?), lightly edit, and re-render via polish_resume. Use when applying to many near-identical roles from a resume that already works.
---

# Polish an existing resume for a similar job

A fast path for when a resume already tuned for a near-identical role is 90% of the answer.
The user **names an existing resume in `output/`** and gives a **new job description**; you
adapt it while **keeping it largely the same**. This deliberately skips the three fresh
sub-agent reviews of the full loop — the review is **you, once, in this conversation**. The
cheap deterministic guards (forbidden-dash, banned-phrase, page-count, ATS keyword, coverage)
still run automatically on every render.

Use the **full loop in `CLAUDE.md`** (relevance review → generate → critique → finalize)
instead when the target is a genuinely different *kind* of role, or when the user asks for the
recruiter reviews. Use this skill to iterate across similar postings.

## Steps

1. **Get the source + the JD.** The user tells you which resume (a stem in `output/`, e.g.
   `acme_swe_2026`) and pastes the new job description. If they haven't named a
   source, ask which resume to build on (offer `mcp__resume__list_resumes`).

2. **Load the starting content.** Call `mcp__resume__get_resume_content(source_name)`.
   - `has_content: true` → edit the returned `content` dict directly (exact round-trip).
   - `has_content: false` → there's no sidecar (older resume); rebuild the content dict by
     mirroring the exact entries and bullets in the returned `tex_source`, then adjust. The
     polish you save will create a sidecar, so next time it round-trips.

3. **Know what will render.** Skim `mcp__resume__get_ui_guidelines()` (`resolved_sections`,
   `voice`, `page`, `selection`) so edits respect this user's sections, page window, and any
   `require_all_from` coverage. Pull `mcp__resume__get_catalogue_index()` (and
   `get_entries(ids)` for specifics) if you're considering swapping an entry in.

4. **One inline self-review — the whole point.** Read the source resume against the new JD and ask:
   - **Still fits?** Keep what maps to this JD; leave the good bones alone.
   - **Missing?** If the JD emphasises something the resume underplays, add the best-matching
     catalogue entry or surface a truthful highlight already available.
   - **Now unnecessary?** Cut or compress what was relevant to the old role but not this one.
   - **Keywords / summary?** Re-key the summary and 2–4 highlights per item to the JD's language
     — truthfully, no invented claims.

   Obey `ui_guidelines.voice`: **no personal pronouns, past tense, strong action verbs, and
   never em-dashes (—)** (use commas, colons, or parentheses). Keep it *similar* — this is a
   polish, not a rebuild. Never copy `narrative` fields verbatim.

5. **Render.** Call
   `mcp__resume__polish_resume(source_name, name, content, company, job_description)`. Pick a
   `name` for the new job (or reuse `source_name` to overwrite). Fix any finding it returns:
   - `page_check` overflow → cut the lowest-relevance entry or trim a highlight.
   - underfill (`pages < target_pages`) → add the next-best entry or expand highlights (never
     stretch margins/fonts, never pad with filler).
   - `ats_check` misses → work the true missing keyword into real content.
   - `selection_check` not ok → restore the missing catalogue `id` (required by
     `selection.require_all_from`).

6. **Optional second pair of eyes.** Only if the user wants extra assurance, offer ONE combined
   final review: `mcp__resume__get_final_review_prompt(name, company, job_description)` run in a
   single fresh `final-reviewer` sub-agent. Not required on this path.

7. **Finalize.** Call `mcp__resume__finalize_resume(name, company, job_description)`. It enforces
   the page window and section coverage; the polish already registered a self-review marker so it
   won't demand a sub-agent critique.

## Notes

- `polish_resume` refuses if `source_name`'s `.tex` doesn't exist — it must be anchored to a real
  resume. If the user means a brand-new kind of role, hand off to the full loop instead.
- Be honest about what ran: this path had **no recruiter sub-agent review**, just your inline
  self-review. If you're unsure an edit is truthful or well-placed, say so or offer the optional
  final review.
