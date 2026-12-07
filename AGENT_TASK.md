# Coding Agent Task Brief — COLA Arabic Voice Studio

Work only in this repository.

## Official cast
- COLA
- BOU LE2CHE
- MR. FEHMEIN

Do not add ABU FADI or any other character unless the owner explicitly authorizes it. Preserve exact spelling and capitalization.

## Non-negotiable constraints
- Free-first. Do not add paid subscriptions, paid API requirements, or credit-based mandatory services.
- Default Edge TTS workflow may require internet but must not require an API key or subscription.
- The three presets currently share ar-LB-RamiNeural with different rate/pitch settings. Never describe them as three separately cloned voices.
- Any optional voice cloning must be consent-based and clearly documented as optional.
- Do not add secrets, tokens, passwords, or personal data.
- Do not modify or connect to ZEEMARK, Agency, Creative Lab, or any other repository.

## Work plan
1. Inspect all tracked files and report the project structure.
2. Read README, REPOSITORY_PLAN, TESTS, requirements, and all source code before editing.
3. Run the existing tests and record baseline results.
4. Audit input validation, error handling, rendering, file paths, and Android/Colab instructions.
5. Fix only reproducible issues; add regression tests for each fix.
6. Verify the pilot lines render in order for the approved cast.
7. Verify notebook steps and document reproducible Android instructions.
8. Run the full test suite again and report exact results.
9. Summarize changed files, limitations, and next safe step.

## Safety
- Do not delete files or rewrite architecture wholesale.
- Do not overwrite owner work without inspecting it.
- Prefer a branch and pull request for non-trivial changes.
- Never claim audio was generated or auditioned unless a WAV was actually rendered and checked.
- Never claim tests passed unless you ran them and can report the result.

## Acceptance criteria
- Existing tests pass.
- Character validation accepts only the three approved names and rejects unapproved names.
- No paid API key is required for the default workflow.
- Android/Colab instructions are accurate and reproducible.
