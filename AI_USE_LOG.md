# AI USE LOG - Member 1 - TEY XIN YI

<!-- SECB3203 prompt log. Policy: PROPOSED - for approval by the SECB3203 course team before circulation to students. Fill in, then run: python tools/check_ai_log.py AI_USE_LOG.md --assessment <key> -->

- Course: SECB3203
- Assessment: Assignment 2
- Student name: Tey Xin Yi
- Matric no: A24CS0201
- Group ID: G04
- AI level: 2
- Tools cited: Google (2026). Antigravity (Gemini). Retrieved 14 December 2026 from https://antigravity.google

## Declaration (tick exactly one)

- [ ] NIL RETURN: I did not use any generative AI tool for this assessment.
- [x] I used AI. Every interaction that influenced my work is logged below. The log is true and complete.

## Entry 1

- Date: 14/12/2026, 22:56
- Tool: Google (2026). Antigravity (Gemini). Retrieved 14 December 2026 from https://antigravity.google
- Purpose: generate-code
- Prompt: Complete my part of the code as member 1 and explain why write that funciton in that way.(attached Assignment 2 Task Distribution & Team Guide.pdf and SECB3203_assignment2_student.docx)
- Output: Implemented Member 1's core functions (`gene_columns`, `clean_expression`, `ExpressionDataset.__init__`, `_validate_table`, `from_raw`, read-only properties, `__len__`, `__repr__`, `matrix`) in `src/a2_expression.py`, drafted 22 unit tests in `tests/test_a2_expression.py`, and explained the rationale behind each function and design decision.
- Verified by: Ran `python -m pytest tests/test_a2_expression.py -v` (22 passed), `python -m pytest tests/test_visible.py -k "clean_expression or dataset" -v` (3 passed), `ruff check src tests/test_a2_expression.py` (0 issues), and checked G04 cleaning log output against `data/expression_raw.csv` (`rows_in=41, rows_out=39, duplicates_removed=1, invalid_removed=1, missing_filled=3`).
- My change: Reviewed every function against the assignment specification and docstrings, confirmed no other members' stubs or read-only `data/` files were modified, and studied the explanations to defend each line in the Q&A.
- Used in: `src/a2_expression.py` (`gene_columns`, `clean_expression`, `ExpressionDataset` core) and `tests/test_a2_expression.py`

## Entry 2

- Date: 14/12/2026, 23:51
- Tool: Google (2026). Antigravity (Gemini). Retrieved 14 December 2026 from https://antigravity.google
- Purpose: hint
- Prompt: what should i write for the role for the first two weeks in the groupcontract
- Output: Suggested mapping the 4-member task split onto the roles listed in Section 2 of `GROUP_CONTRACT.md` (Coordinator, Reviewer, Tester, Analyst) and drafting a cyclic two-week role rotation rule.
- Verified by: Checked against Section 2 of `GROUP_CONTRACT.md` and the Assignment 2 Task Distribution guide.
- My change: Adapted the Coordinator role description and cyclic rotation rule into `GROUP_CONTRACT.md` with teammates' agreed details.
- Used in: `GROUP_CONTRACT.md` (Sections 1 and 2)

<!-- Copy the whole 'Entry' block for each extra interaction: ## Entry 2, ## Entry 3 ... -->

# AI USE LOG - Member 2 - NAJIHAH KHAN

<!-- SECB3203 prompt log. Policy: PROPOSED - for approval by the SECB3203 course team before circulation to students. Fill in, then run: python tools/check_ai_log.py AI_USE_LOG.md --assessment <key> -->

- Course: SECB3203
- Assessment: Assignment 2
- Student name: Najihah Binti Azhan Khan
- Matric no: A24CS0144
- Group ID: G04
- AI level: 2
- Tools cited: Google (2026). Gemini. Retrieved 18 December 2026 from https://gemini.google.com

## Declaration (tick exactly one)

- [ ] NIL RETURN: I did not use any generative AI tool for this assessment.
- [x] I used AI. Every interaction that influenced my work is logged below. The log is true and complete.

## Entry 1

- Date: 18/12/2026, 1:32
- Tool: Google (2026). Gemini. Retrieved 18 December 2026 from https://gemini.google.com
- Purpose: explain
- Prompt: based on the pdf list to me one by one what i need to do as a member 2 and refer docs so it align with lecturer wants
- Output: Summarised Member 2's responsibilities (Metadata & Summaries Lead) across src/a2_expression.py (with_metadata, group_summary, to_csv), tests/test_a2_expression.py, docs/interpretation.md (Part 2), Git commits, AI_USE_LOG.md, GROUP_CONTRACT.md, Q&A prep, and verification commands aligned with the assignment specifications.
- Verified by: Read the docs and task distribution given.
- My change: accepted the task as a checklist
- Used in: AI_USE_LOG.md (and used as a planning checklist for src/a2_expression.py, tests/test_a2_expression.py, and docs/interpretation.md Part 2)

## Entry 2
- Date: 19/12/2026, 14:11
- Tool: Google (2026). Gemini. Retrieved 18 December 2026 from https://gemini.google.com
- Purpose: generate text
- Prompt: I pasted question 2 in interpretation.md draft the answer for me
- Output: Drafted a Markdown template for Part 2 of docs/interpretation.md covering the largest treated-vs-control mean difference, batch balance comparison, synthetic-data caveats, and next checks using placeholders where CSV outputs were not provided.
- Verified by: Compared against the assignment's docs/interpretation.md requirements and synthetic-data honesty rules; will verify exact numbers against results/group_summary.csv, results/group_summary_batch.csv, and data/sample_metadata.csv.
- My change: Replaced placeholders with actual computed values from the CSVs and adjusted batch-balance wording to match the observed counts and spread.
- Used in: docs/interpretation.md
<!-- Copy the whole 'Entry' block for each extra interaction: ## Entry 2, ## Entry 3 ... -->

# AI USE LOG - Member 3 - DASNEEM BANU

<!-- SECB3203 prompt log. Policy: PROPOSED - for approval by the SECB3203 course team before circulation to students. Fill in, then run: python tools/check_ai_log.py AI_USE_LOG.md --assessment <key> -->

- Course: SECB3203
- Assessment: Assignment 2
- Student name: DASNEEM BANU BINTI HAJA
- Matric no: A24CS0066
- Group ID: G04
- AI level: 2
- Tools cited: Google (2026). Gemini. Retrieved 18 December 2026 from https://gemini.google.com

## Declaration (tick exactly one)

- [ ] NIL RETURN: I did not use any generative AI tool for this assessment.
- [x] I used AI. Every interaction that influenced my work is logged below. The log is true and complete.

## Entry 1

- Date: 18/12/2026, 10:45AM
- Tool: Google (2026). Gemini. Retrieved 18 December 2026 from https://gemini.google.com
- Purpose: generate-code
- Prompt: act as ai tutor level 2 and let me know step by step, what should i do as member 3 based on the file given.
- Output: Provided explanations, implementation structure, and unit test templates with hand-calculated assertions for the Member 3 functions and edge cases.
- Verified by: Ran python -m pytest (all Member 3 unit tests passed; 35/36 total, with 1 failing on unimplemented Member 4 rank_genes) and ruff check src (clean).
- My change: Reviewed and adapted the code to match the assignment docstrings and params (min_cpm=10000, min_samples=8, pseudocount=2.0), and verified all assertions against hand calculations.
- Used in: src/a2_expression.py (cpm, log2, zscore, filter_genes, counts_to_dataset) and tests/test_a2_expression.py

## Entry 2

- Date: 18/12/2026, 12:15 PM
- Tool: Google (2026). Gemini. Retrieved 18 December 2026 from https://gemini.google.com
- Purpose: review
- Prompt: I ran python -m pytest (35 passed, 1 failed for Member 4's part) and ruff check src after adding my tests. VS Code Pylance shows reportMissingImports on a2_expression...is that harmless or need fix??
- Output: Confirmed all Member 3 unit tests passed and ruff was clean; explained that the Pylance warning is caused by pytest.ini adding src/ at runtime and suggested adding python.analysis.extraPaths in .vscode/settings.json.
- Verified by: Ran python -m pytest (35 passed) and ruff check src (All checks passed!).
- My change: Accepted the Git commit commands and ignored the harmless Pylance warning without committing local VS Code settings.
- Used in: tests/test_a2_expression.py (verification & commit workflow)

## Entry 3

- Date: 18/12/2026, 12:30 PM
- Tool: Google (2026). Gemini. Retrieved 18 December 2026 from https://gemini.google.com
- Purpose: generate-text
- Prompt: I shared docs/interpretation.md..now help me draft sentences for section 3.
- Output: Drafted concise Part 3 text covering the CPM filtering numbers and rationale, statistical limits of small sample sizes (n=4 per group), and why largest |t| and fold change can differ, with a placeholder for Member 4's ranking_counts.csv results.
- Verified by: Ran Python one-liner on data/counts_matrix.csv using data/params.json to verify gene counts (20 before, 19 after, 1 removed), checked docs/interpretation.md template, and ran ruff check src.
- My change: Inserted the exact verified numbers (20, 19, 1; min_cpm=10000, min_samples=8), removed Part 4 from my draft so only Part 3 is edited, and kept the placeholder note for Member 4.
- Used in: docs/interpretation.md (Section 3: The counts pipeline)


<!-- Copy the whole 'Entry' block for each extra interaction: ## Entry 2, ## Entry 3 ... -->

# AI USE LOG - Member 4 - ZARIFF AZAM

<!-- SECB3203 prompt log. Policy: PROPOSED - for approval by the SECB3203 course team before circulation to students. Fill in, then run: python tools/check_ai_log.py AI_USE_LOG.md --assessment <key> -->

- Course: SECB3203
- Assessment: Assignment 2
- Student name: ZARIFF BIN MOHAMMAD AZAM
- Matric no: A24CS0217
- Group ID: G04
- AI level: 1
- Tools cited: Anthropic (2026). Claude (3.5 Sonnet). Retrieved 17 December 2026 from https://claude.ai/

## Declaration (tick exactly one)

- [ ] NIL RETURN: I did not use any generative AI tool for this assessment.
- [x] I used AI. Every interaction that influenced my work is logged below. The log is true and complete.

## Entry 1

- Date: <Date and time of the interaction>
- Tool: <Tool name, version, access date and URL (UTM citation format)>
- Purpose: <One of: explain, hint, review, debug, generate-code, generate-text, tests-plan, other>
- Prompt: <The exact prompt you typed (paste it)>
- Output: <What the AI gave back, in 1 to 3 lines (attach the full text if you used it)>
- Verified by: <How you checked it: ran pytest, read the docs, compared with data, asked lecturer>
- My change: <What you accepted, rejected or rewrote, and why>
- Used in: <File and function, or report section, where it ended up (or 'not used')>

<!-- Copy the whole 'Entry' block for each extra interaction: ## Entry 2, ## Entry 3 ... -->

