# STE-lite: writing rules

ASD-STE100 (Simplified Technical English, Issue 9, 2025) is a controlled language from aircraft maintenance. It has 53 writing rules and a dictionary of about 900 approved words. The full standard is strict. Use **STE-lite** by default: about 80% of the way. It keeps the rules that make text easy to read and drops the ones that make an explanation stiff or wrong.

Use **strict STE** only when the user asks for real ASD-STE100 compliance (manuals, procedures, safety text). Then also apply the strict additions at the end of this file.

## Contents
1. Rule 0: meaning first
2. Classify the text
3. Sentence rules
4. Word rules
5. Verb rules
6. Structure rules
7. Safety text
8. Word swaps
9. Self-check
10. Strict additions

## 1. Rule 0: meaning first

Never change a fact to satisfy a rule. A clear sentence that says something false is worse than a long sentence that is true. LLMs fail in four known ways when they force STE:

| Failure | Bad rewrite | Why it is wrong |
|---|---|---|
| Nearest-word swap | "data can be lost" → "data can decrease" | Changes the fact |
| Object dropped | "helps the service scale" → "helps the service increase" | Increase what? |
| Hedge deleted | "can cause a leak" → "causes a leak" | A possibility became a certainty |
| Agent invented | "backups should be taken" → "the team must make backups" | The source named no team |

When no plain word carries the meaning: restructure the sentence, use a phrase ("get access to", "make sure that"), or keep the exact term and define it once.

## 2. Classify the text

| | Procedure (tells the reader what to do) | Description (explains how or why) |
|---|---|---|
| Form | Imperative: "Open the valve." | Statement: "The valve opens." |
| Voice | Active only | Active where possible |
| Max sentence length | 20 words | 25 words |
| Unit | One instruction per sentence | One topic per paragraph |

Keep procedures and descriptions in separate blocks. Explanations are mostly description; steps the reader must do are procedure. Number procedure steps.

## 3. Sentence rules

- One idea per sentence. Split at "and", "which", "while", "so that" when a second idea starts.
- Put the condition first: "If the light is red, stop the pump." Not "Stop the pump if the light is red."
- Keep subject, verb and articles. Do not write telegraph style ("Open valve, check flow").
- Prefer short sentences (8 to 15 words). The limits above are ceilings.
- Use a vertical list for three or more parallel items, steps or conditions.

## 4. Word rules

- **One word, one meaning.** Pick one term for one thing and keep it. If you call it "the server" once, do not call it "the host" later.
- Use the common word: use, start, end, help, show, get, make sure, before, after, about (= concerning).
- Technical names are allowed: product names, API names, field names, units, domain terms. Define each new one once, in plain words, the first time it appears.
- Noun clusters: max 3 words ("hydraulic reservoir pump"). Break longer ones with "of" or "for": "the pressure of the fuel in the left tank".
- Keep "the", "a", "this". Do not drop them to save words.
- No idioms, no metaphors that a non-native reader could take literally ("under the hood", "kick off", "boil down to").
- Numbers: use digits with units ("10 minutes", "3 bar").

## 5. Verb rules

- Use simple tenses: present ("closes"), past ("closed"), future ("will close"), imperative ("close"), infinitive ("to close").
- Past participle only as an adjective: "the closed valve".
- Avoid -ing as a verb ("the valve is closing"). Allowed inside a name ("landing gear") or as a plain noun where no clearer word exists.
- Avoid perfect tenses ("has closed", "had been").
- Modals: use **can** (ability or possibility) and **must** (obligation). Replace may / might / could with "can" or with a stated condition. Replace should / shall with "must" or the imperative. But do not delete a hedge: "could fail" becomes "can fail", not "fails".
- Avoid the passive in procedures. In descriptions it is allowed when the agent is unknown or not important.
- Use a real verb, not a noun built from a verb: "Install the pump", not "Do the installation of the pump".

## 6. Structure rules

- Max 6 sentences per paragraph. One topic per paragraph.
- Start each section with the main point (what it is, or what to do). Then the detail.
- Headings that say the content: "How the pump fills the tyre", not "Overview".

## 7. Safety text

- **WARNING:** risk of injury or death. **CAUTION:** risk of damage to equipment or data.
- Put it before the step it applies to.
- First a clear command, then the risk: "WARNING: Do not touch the brake unit until it is cool. Hot parts can cause injury."

## 8. Word swaps

| Do not use | Use |
|---|---|
| utilize, leverage, employ | use |
| commence, initiate, begin | start |
| terminate, conclude | stop, end |
| ensure | make sure |
| prior to | before |
| subsequent to, following | after |
| in order to | to |
| approximately | about (STE-lite only; in strict STE keep APPROXIMATELY, because "about" means "concerned with") |
| sufficient | enough |
| numerous | many |
| facilitate | help |
| demonstrate | show |
| obtain, acquire | get |
| require | need |
| replenish | fill |
| modify | change |
| indicate | show |
| additional | more |
| however | but |
| therefore, thus | so |
| in the event that | if |
| due to the fact that | because |
| it is imperative that | you must |
| a number of | some, many (or the number) |
| at this point in time | now |

`scripts/ste_lint.py` checks sentence length, these words, modals and -ing/perfect forms. It is a helper, not a judge: a flagged technical term can stay.

## 9. Self-check (do this before you answer)

1. Compare with the source or your plan, claim by claim. Is every fact, number, condition and hedge still there?
2. Run `python scripts/ste_lint.py <file>` (or pipe text in). Fix real problems. Leave flagged terms that are correct technical names.
3. Read it as a non-native reader. Any word that could have two meanings? Any sentence with two ideas?

## 10. Strict additions (only when the user asks for real ASD-STE100)

- Use only dictionary words in their approved meaning and part of speech, plus declared technical names and technical verbs. Examples: "close" is a verb only (adjective = "near"); "check" is a noun only ("do a check of"); "about" means "concerned with", so write "approximately" for a rough number ("approximately 0.5 litres").
- Some STE-lite swaps do not apply in strict mode. The word swap table is for readability; the dictionary decides in strict mode. When the two disagree, follow the dictionary and run the linter with `--strict`.
- No passive in procedures, at all.
- Write approved words in the dictionary sense only; when unsure, say so and flag the word instead of guessing a ruling.
- The official standard is a free PDF from asd-ste100.org. Point the user there for certification-level work: this file is a summary, not the standard.
