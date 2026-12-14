# AI Writing Pattern Catalog

Source: Wikipedia:Signs of AI writing (https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)

## 1. Undue Emphasis on Significance, Legacy, and Broader Trends

**Watch words / phrases:**
stands/serves as; is a testament/reminder; a vital/significant/crucial/pivotal/key role/moment; underscores/highlights its importance/significance; reflects broader; symbolizing its ongoing/enduring/lasting; contributing to the; setting the stage for; marking/shaping the; represents/marks a shift; key turning point; evolving landscape; focal point; indelible mark; deeply rooted

**Behavior:** Puffs up importance by linking arbitrary details to grand narratives. Adds hedging preambles ("X is of relatively low importance, but...") before puffing anyway.

## 2. Canned Emphasis on Notability, Attribution, and Media Coverage

**Watch words / phrases:**
independent coverage; local/regional/national media outlets; music/business/tech outlets; trade publications; profiled in; written by a leading expert; active social media presence

**Behavior:** Lists sources to prove notability, often echoing Wikipedia guideline wording. Emphasizes sources in body text even for trivial mentions. Specifies source types unnecessarily.

## 3. Superficial Analyses

**Watch words / phrases:**
highlighting/underscoring/emphasizing; ensuring; reflecting/symbolizing; contributing to; cultivating/fostering; encompassing; enhancing; valuable insights; align/resonate with

**Behavior:** Tacks present-participle phrases onto factual sentences. Vaguely attributes significance to third parties. Claims phenomena "generated debate about" or "shaped emerging policy discussions."

## 4. Promotional and Advertisement-like Language

**Watch words / phrases:**
boasts a; vibrant; rich; profound; enhancing; showcasing; exemplifies; commitment to; natural beauty; nestled; in the heart of; groundbreaking; renowned; featuring; diverse array

**Subtypes:**
- Cultural heritage: constantly reminds reader of importance of heritage/traditions.
- Press-release tone for people/companies: "These projects align with X's goals..."
- Subtly positive (newer LLMs) rather than blatantly superlative.

## 5. Vague Attributions and Overgeneralization of Opinions

**Watch words / phrases:**
Industry reports; Observers have cited; Experts argue; Some critics argue; several sources/publications (when only few cited); such as (before exhaustive lists)

**Behavior:** Weasel wording. Exaggerates how widely held a view is. Mentions "reviewers" or "scholars" while citing only one.

## 6. Outline-like Conclusions about Challenges and Future Prospects

**Watch words / phrases:**
Despite its... faces several challenges...; Despite these challenges; Challenges and Legacy; Future Outlook

**Behavior:** Rigid formula: starts with "Despite its [positive words], [subject] faces challenges..." Ends with vague positivity or speculation about initiatives.

## 7. Leads Treating Broad Titles as Proper Nouns

**Behavior:** Defines list-article titles or abstract concepts as if they were standalone entities ("Catchment area (health) refers to...").

## 8. High Density of "AI Vocabulary" Words

**Era-specific overused words:**

2023 – mid-2024 (GPT-4):
Additionally; boasts; bolstered; crucial; delve; emphasizing; enduring; garner; intricate/intricacies; interplay; key (as adjective); landscape (abstract); meticulous/meticulously; pivotal; underscore; tapestry; testament; valuable; vibrant

mid-2024 – mid-2025 (GPT-4o):
align with; bolstered; crucial; emphasizing; enhance; enduring; fostering; highlighting; pivotal; showcasing; underscore; vibrant

mid-2025+ (GPT-5):
emphasizing; enhance; highlighting; showcasing (plus notability/attribution words)

Grok-specific:
causal; empirical; correlate; underscore

Comments-specific:
concrete (as in "concrete evidence")

**Behavior:** Overuse of specific words that spiked post-2022. Words co-occur in clusters.

## 9. Avoidance of Basic Copulatives

**Watch constructions:**
serves as/stands as/marks/represents [a]; boasts/features/maintains/offers [a]; refers to (instead of direct definition)

**Behavior:** Replaces simple "is/are" with elaborate marketing verbs. Example: "Gallery 825... is LAAA's exhibition arm" becomes "Gallery 825... serves as LAAA's exhibition space." Uses "was a candidate" → "ventured into politics as a candidate."

## 10. Negative Parallelisms

**Patterns:**
- Not only X but also Y / It is not just X, it's also Y
- Not X, but Y / It's not..., it's...
- X rather than Y (sometimes reversed)

**Behavior:** Clears up nonexistent misconceptions. Overuses contrastive conjunctions.

## 11. Rule of Three

**Behavior:** Overuses tripartite structures: "adjective, adjective, adjective" or "short phrase, short phrase, and short phrase." Often used to make superficial analysis seem comprehensive. Lists often come in threes.

## 12. Lexical Diversity / Elegant Variation

**Behavior:** Over-replaces repeated nouns with synonyms to avoid repetition. Creates unnatural synonym stacks within paragraphs. Human writers often repeat key terms for clarity; LLMs substitute furiously.

## 13. Title Case

**Behavior:** Capitalizes all main words in section headings: "Impact of Technology and Digitalization" instead of "Impact of technology and digitalization."

## 14. Overuse of Boldface

**Behavior:** Boldfaces every instance of a keyword, especially in "key takeaways" fashion. Bold used for emphasis rather than semantic necessity.

## 15. Inline-Header Vertical Lists

**Behavior:** Lists where each item is **Bold Header:** descriptive text. Often uses bullet substitutes (•, -, #, emoji). No punctuation separating header from body.

## 16. Overuse of Em Dashes

**Behavior:** Uses em dashes (—) more frequently than human writers, often where commas, parentheses, or colons belong. Formulaic, sales-like emphasis. Often surrounded by spaces (contrary to typographic norms).

## 17. Unusual Use of Tables

**Behavior:** Creates tiny tables that should be prose or standard infoboxes.

## 18. Curly Quotation Marks and Apostrophes

**Behavior:** Uses “...” and ‘...’ instead of "...". Uses curly apostrophe (’) instead of straight ('). May mix curly and straight inconsistently.

## 19. Skipping Heading Levels

**Behavior:** Skips level 2 headings (`==`) and starts sections at level 3 (`===`) when using wikitext.

## 20. Thematic Breaks Before Headings

**Behavior:** Inserts `----` before every heading (Markdown habit).

## 21. Collaborative Communication

**Watch words / phrases:**
I hope this helps; Of course!; Certainly!; You're absolutely right!; Would you like...; is there anything else; let me know; more detailed breakdown; here is a

**Behavior:** Pastes chatbot correspondence into article text or comments. Explicitly mentions Wikipedia policies or gives incorrect/misleading advice with false confidence.

## 22. Knowledge-Cutoff Disclaimers and Speculation

**Watch words / phrases:**
As of [date]; Up to my last training update; as of my last knowledge update; While specific details are limited/scarce; not widely available/documented/disclosed; ...in the provided/available sources/search results...; based on available information

**Behavior:** Inserts disclaimers about missing information. Speculates about what unknown facts "likely" are. Claims subjects "maintain a low profile" or "keep personal details private" as filler.

## 23. Phrasal Templates and Placeholder Text

**Behavior:** Leaves Mad-Libs-style blanks unfilled: "[Describe the specific section...]". Inserts placeholder URLs, dates, or names: INSERT_SOURCE_URL_30, PASTE_SPOTIFY_TRACK_URL_HERE, 2025-XX-XX, [Your Name].

## 24. Markup Leakage

**Behavior:**
- Uses Markdown `#` headings instead of wikitext `==`.
- Uses `*bold*` or `**bold**` instead of `'''bold'''`.
- Uses `---` instead of `----`.
- Puts attempted wikitext inside Markdown code fences (```).
- Leaves triple backticks in text.

## 25. Broken Wikitext

**Behavior:** Generates garbled template syntax, malformed tags, impossible category or template names.

## 26. Reference and Citation Artifacts

**Behaviors and markers:**
- `turn0search0`, `turn0image0`, `turn0news0`, `turn0file0` (ChatGPT PUA markers).
- `contentReference[oaicite:X]{index=X}` (ChatGPT bug).
- `oai_citation` markers.
- `+1` or `Wikipedia+1` appended to sentences.
- `attached_file:X` (Perplexity).
- `<grok_card>` or `grok_render_citation_card_json` (Grok).
- `【85†L261-269】` lenticular-bracket citations (DeepSeek).
- `[cite: 17]` markers (Gemini).
- `({"attribution":{"attributableIndex":"X-Y"}})` JSON attribution tags (ChatGPT).
- `:::writing{variant="document" id="NUMBER"}` (recent LLM artifact).
- UTM parameters: `utm_source=openai`, `utm_source=chatgpt.com`, `utm_source=copilot.com`, `referrer=grok.com`.

## 27. Citation Quality Issues

**Behaviors:**
- Multiple broken external links in a new article.
- Invalid ISBN checksums or unresolvable DOIs.
- DOIs that resolve to unrelated articles.
- Book citations without page numbers or URLs.
- Incorrect named-reference reuse syntax.
- Footnote markers like `↩` instead of standard superscript linking.
- Access dates unexpectedly old relative to edit date.

## 28. Named References Declared but Unused

**Behavior:** Puts references in `<references>` block without citing them inline, producing cite errors.

## 29. Comment-Specific Overreach

**Behaviors:**
- Misquotes policies or cites made-up shortcuts.
- Transcludes maintenance banners unnecessarily.
- Assures others "to ensure the article adheres to Wikipedia's..."
- Asks for input to determine what parts need improvement.
- Accuses critics of acting on speculation or presenting no evidence.

## 30. Exhaustive Edit Summaries

**Behavior:** Formal first-person paragraphs that echo policy text, enumerate what was "ensured" or "avoided," and include verbose justifications of minor edits. Often contains AI vocabulary, emoji, or list formatting.

## 31. AfC Draft Artifacts

**Behaviors:**
- "Submission statements" supposedly for reviewers explaining why the subject is notable.
- Pre-placed `{{AfC submission|d}}` decline templates.
- Maintenance templates that should not yet exist in a draft.

## 32. Permissions-Gaming Mass Edits

**Behavior:** Rapid, unconstructive edits across disparate topics to grind edit counts. Often AI-generated filler text.

## 33. Pronounced Style Shifts

**Behavior:** Sudden jump to flawless grammar or different English variety (American vs British vs Indian) compared to older edits by the same user.

## 34. Ineffective / Historical Indicators (Known False Positives)

Do NOT flag these as definitive AI evidence:
- Perfect grammar alone.
- Mix of casual and formal registers.
- "Bland" or "robotic" prose.
- "Fancy" academic prose.
- Letter-like formatting in isolation.
- Transition words like "Additionally" in isolation.
- Unsourced content alone.
- Correct wikitext.
- Bizarre but explainable wikitext errors.

Historical (mostly obsolete but may appear in old drafts):
- Didactic disclaimers: "It's important to note that...", "worth noting", "may vary".
- Section summaries: "In summary", "In conclusion", "Overall" as paragraph closers.
- Prompt refusals: "As an AI language model, I can't...", "I'm sorry".
- Abrupt cut offs mid-sentence.
- Outdated access-date parameters.

## 35. Positive Human Indicators

If present, these suggest the text may already be human-written (do not rewrite unless other tells appear):
- Text predates November 30, 2022 (safe to assume human).
- Author can explain editorial choices with specific source references.
- Uses simple "is/has" constructions, simpler verb synonyms, superlative statements, hedging qualifiers, and plain connectors.
