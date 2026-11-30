# Preliminary state of the art

## Search protocol

Protocol fixed on 2026-11-16, before any query in a bibliographic database. It is a scoped review carried out by three students in a few hours, not a full systematic literature review; its structure follows the guidelines of Kitchenham and Charters [M3], complemented by [M4], and its reporting follows the flow of PRISMA 2020 [M1].

### Question

Which published approaches let an engineer query or act on a digital thread (requirements, system models, tests) through a large language model, and how do they ground their answers in the links between artifacts?

Each work is read for: (a) the artifacts and standards involved; (b) the grounding mechanism (retrieval over text, knowledge graph, tools); (c) how the approach is evaluated, against which baseline and with which metrics.

### Sources

| Source | Access | Fields searched |
| --- | --- | --- |
| IEEE Xplore | UC3M library | All Metadata (command search) |
| Scopus | UC3M library | Title, abstract, keywords |
| Other methods | See below | |

### Search strings

Period: 2020 to 2026. The question concerns systems built on large language models, and we take GPT-3, described in 2020 [M6], as the first model usable for the tasks studied here; this starting point is our choice, not a claim of that paper. Earlier foundational works, for example on the digital thread or on traceability, are not excluded from the state of the art: they enter through snowballing or other methods and are labelled as such. Language: English.

S1, main string:

- Scopus: `TITLE-ABS-KEY ( ( "digital thread" OR "authoritative source of truth" ) AND ( "knowledge graph" OR ontology ) AND ( "large language model" OR LLM OR "generative AI" ) AND ( MBSE OR SysML OR traceability ) ) AND PUBYEAR > 2019`
- IEEE Xplore: `("All Metadata":"digital thread" OR "All Metadata":"authoritative source of truth") AND ("All Metadata":"knowledge graph" OR "All Metadata":ontology) AND ("All Metadata":"large language model" OR "All Metadata":LLM OR "All Metadata":"generative AI") AND ("All Metadata":MBSE OR "All Metadata":SysML OR "All Metadata":traceability)`, years 2020 to 2026

S2, wider string (S1 has four conjunctive groups and is expected to return few records):

- Scopus: `TITLE-ABS-KEY ( ( "large language model" OR LLM OR "generative AI" OR "retrieval-augmented generation" ) AND ( MBSE OR SysML OR "model-based systems engineering" OR "digital thread" ) AND ( traceability OR "knowledge graph" OR "impact analysis" OR "question answering" ) ) AND PUBYEAR > 2019`
- IEEE Xplore: `("All Metadata":"large language model" OR "All Metadata":LLM OR "All Metadata":"generative AI" OR "All Metadata":"retrieval-augmented generation") AND ("All Metadata":MBSE OR "All Metadata":SysML OR "All Metadata":"model-based systems engineering" OR "All Metadata":"digital thread") AND ("All Metadata":traceability OR "All Metadata":"knowledge graph" OR "All Metadata":"impact analysis" OR "All Metadata":"question answering")`, years 2020 to 2026 (string written in full on 2026-11-16, as run; the protocol frozen before the queries described it as "the same three groups with All Metadata")

Refinement. There is no fixed cap on the number of records. If a string returns more than 100 records in one database, the string is refined until the volume is at most 100, and every iteration is recorded (string as run, date, number of records, reason for the change). A refinement may only add or tighten a group of terms; it never removes records after reading them. A cap is a last resort: if one is used, the sorting criterion (relevance as ranked by the database) and the number of records left unscreened are reported as a threat to validity.

### Record of the queries

| Database | String and iteration | Date | Records returned | Reason for the change | Export file |
| --- | --- | --- | --- | --- | --- |
| IEEE Xplore | S1, iteration 1 (Command Search, years 2020 to 2026) | 2026-11-16, about 20:13 | 1 | None | `ieee-s1.csv` |
| IEEE Xplore | S2, iteration 1 (Command Search, years 2020 to 2026) | 2026-11-16, about 20:13 | 13 | None | `ieee-s2.csv` |
| Scopus | S1, iteration 1 (Advanced search, Documents) | 2026-11-16, before 20:19 | 0 | None | None (no record) |
| Scopus | S2, iteration 1 (Advanced search, Documents) | 2026-11-16, about 20:19 | 50 | None | `scopus-s2.csv` |

Queries run by Ferdinand Lacroix after the protocol was merged (pull request 6). Times are those of the export files, Europe/Paris. No string returned more than 100 records, so no refinement was made. Records identified: 64; after removal of duplicates between the result sets (by DOI, then by normalised title): 53.

Reduced exports (title, year, source, type, DOI, origin) are kept in `references/search-2026-11-16/` so that the counts can be recomputed.

Deviations from the protocol as frozen:

- Two invalid attempts were made and are not counted. The Scopus S1 string was pasted by mistake into IEEE Xplore. The Scopus S1 string was first run in the basic search, which wrapped it in a second `TITLE-ABS-KEY` so that `PUBYEAR` ended up inside it; it was run again in the advanced search, which returned 0 record, the only result counted.
- The IEEE Xplore S2 string was written in full only when it was run.
- The protocol said that the exports would be kept in the repository. Only reduced exports are published, because the repository is public and the terms of use of the databases for full exports with abstracts were not established; the reason is given in the README of that folder.
- The Scopus strings have no upper year bound. The 6 records dated 2027 are excluded: 3 are whole proceedings volumes, counted under exclusion criterion 1 by step 1 of the screening procedure, and 3 are articles, counted under inclusion criterion 3. An earlier version of this page counted the 6 under inclusion criterion 3.
- Screening with AI assistance. The protocol planned a screening by one member, with a second member on a 20 % sample. The sample (11 records) was screened in this way, by two members and without AI. For the 42 other records, each of the two members had the decisions proposed by an AI assistant from the title and the abstract, then verified and validated them; the depth of the verification varied from record to record. Details in [AI usage](../ai-usage.md).

Interpretation of the criteria, fixed on 2026-11-16 before the screening and given to both screeners: a record that describes a whole proceedings volume (type "Conference review" in Scopus) is not an individual work and is excluded under exclusion criterion 1. The protocol does not name this case; 12 of the 53 records are of this type.

Screening procedure (communicated to both screeners on 2026-11-16 before screening; committed after). The protocol frozen before the queries lists the criteria but neither the order in which they are applied nor what to do in case of doubt. Both screeners received and applied the following steps; an excluded record is counted under one criterion, the first that applies in this order:

1. Whole proceedings volume, editorial, tutorial or position text without results: exclude, exclusion criterion 1. Year outside 2020 to 2026 or not in English: exclude, inclusion criterion 3.
2. No large language model or generative AI: exclude, inclusion criterion 1.
3. The model does not work on engineering artifacts (requirements, system models, tests, or their links): code only, exclusion criterion 4; manufacturing or operations data only, exclusion criterion 2; otherwise inclusion criterion 1.
4. None of traceability, impact analysis, question answering over models, knowledge graph or ontology of the artifacts, generation of artifacts with validation: exclude, inclusion criterion 2.
5. No evaluation or demonstration on a set of artifacts: exclude, exclusion criterion 1.
6. Otherwise include. In case of doubt from the abstract alone, the record is included and flagged; the doubt is settled on the full text.

The evidence that this procedure predates the screening is its sending to the second screener, not a commit: it was written into this page after the double screening of the sample.

Clarifications decided by both screeners on 2026-11-16, after the double screening of the sample. They are not part of the procedure above and do not change the decisions used for the agreement:

- A literature review without its own evaluation is excluded under exclusion criterion 1, at step 1. Effect: one record of the sample (R37), excluded by both screeners under different criteria, is counted under exclusion criterion 1.
- 3D CAD geometry is not a system model in the sense of inclusion criterion 1. This rule is applied at the full-text stage; at the title and abstract stage the record concerned (R42) stays included with a doubt, as both screeners decided.

### Selection

Inclusion criteria (all must hold):

1. The work uses a large language model on systems engineering or software engineering artifacts (requirements, models, tests, or the links between them).
2. It addresses at least one of: traceability, impact analysis, question answering over models, a knowledge graph or ontology of the artifacts, generation of model or test artifacts with validation.
3. It is a journal article, a conference paper or a preprint with identifiable authors, in English, dated 2020 to 2026.

Exclusion criteria (any one excludes):

1. No evaluation or demonstration on a set of artifacts (position papers, editorials, tutorials).
2. The digital thread or the knowledge graph concerns manufacturing or operations data only, with no engineering artifacts.
3. Full text not accessible through UC3M, or duplicate of a record already kept (the journal version is kept over the preprint).
4. Code generation or code completion only.

Steps:

1. Remove duplicates between the result sets.
2. Screen titles and abstracts against the criteria, by one member. A second member, the one who does not run the searches, independently screens a random 20 % of the titles, drawn with a recorded seed. The agreement is reported as Cohen's kappa [M5] together with the 2 x 2 table of decisions, without a qualitative label; disagreements are resolved by discussion and counted.
3. Read the full text of the remaining records.
4. Apply the quality criteria of the next section to each.
5. Keep 8 works, of which at least 3 papers and 1 tool. When more than 8 pass, they are ranked by verdict (Strong before Adequate), then by the number of reading points (a) to (c) they answer, then by year. The 3 closest works are read in full.

### Other methods

Counted separately in the flow, never merged with the database counts:

- the candidates of the web search of 2026-10-29 (strings and sources: main string above and the complementary strings `"large language model" AND SysML`, `"retrieval-augmented generation" AND traceability`, `"knowledge graph" AND "large language model" AND roadmap`, `"digital thread" AND review`; web search, publisher pages and Crossref metadata) that the two databases do not return;
- backward and forward snowballing from the works kept, limited to one level [M2];
- tools and standards, which are not indexed as papers and are found on vendor or project sites.

For each of the 8 works kept, the comparison table states its origin: IEEE Xplore, Scopus, both, or other method.

### Flow to report

| Stage | Databases | Other methods |
| --- | --- | --- |
| Records identified | per database and string | per method |
| Duplicates removed | | |
| Records screened (title and abstract) | | |
| Records excluded, with the count per exclusion criterion | | |
| Full texts assessed | | |
| Full texts excluded, with reasons | | |
| Works included | | |

### Result of the screening (title and abstract)

Database records, screened on 2026-11-16. Decisions per record: `references/search-2026-11-16/screening-decisions.csv`; decisions of both screeners on the sample: `screening-sample.csv` in the same folder. Both files and the counts below are produced by `scripts/screening_flow.py`.

| Stage | Count |
| --- | --- |
| Records identified (IEEE Xplore S1: 1, S2: 13; Scopus S1: 0, S2: 50) | 64 |
| Duplicates removed | 11 |
| Records screened (title and abstract) | 53 |
| Records excluded | 26 |
| of which exclusion criterion 1 (12 are whole proceedings volumes) | 18 |
| of which exclusion criterion 2 | 3 |
| of which inclusion criterion 3 (articles dated 2027) | 3 |
| of which inclusion criterion 1 | 1 |
| of which exclusion criterion 4 | 1 |
| Records sent to full-text assessment (14 are flagged as doubtful) | 27 |

Agreement on the double screening sample (11 records, screened without AI by Ferdinand Lacroix and Séléné Colle Conte):

| | Screener 2: include | Screener 2: exclude |
| --- | --- | --- |
| Screener 1: include | 5 | 0 |
| Screener 1: exclude | 0 | 6 |

Observed agreement 1.0, expected agreement 0.504, Cohen's kappa 1.0 [M5]. On 11 records this value is unstable and says little beyond the absence of disagreement on this sample. One record (R37) was excluded by both screeners under different criteria.

For the 42 other records, the two AI-assisted files gave the same decision on 39 records and differed on 3 (R25, R31, R46), which are kept for full-text assessment under the doubt rule. This figure is not an agreement in the sense of the protocol: both files started from the same sheet, which showed the first screener's decisions on the sample.

Of the 26 exclusions, 6 belong to the sample, 13 follow mechanically from the type or the year of the record (10 proceedings volumes outside the sample, 3 articles dated 2027), and 7 rest on a judgement made with AI assistance (R16, R17, R18, R19, R39, R44, R52); these 7 were re-read by the members.

Sensitivity to the period. Three articles (R23, R24, R29) are dated 2027 by Scopus. Their publisher pages, read on 2026-11-29, show that they were online in 2026 (2026-08-25, 2026-10-07 and 2026-10-30) in volumes dated January and February 2027. They are excluded under inclusion criterion 3, as fixed before the screening, and we did not change this reading after seeing the results (decision A4-Z). Screened on title and abstract against the other criteria by two members without AI (decision A4-ZS), all three would have been included: agreement 3 of 3, R29 being a doubt for both screeners since its abstract does not name a language model. Counting them by their online date would therefore move 3 records out of the exclusions (23 instead of 26) and send 30 records to full-text assessment instead of 27. R23 and R29 cite selected works (R36 and OM1) and so come back through snowballing, but the same reading of inclusion criterion 3 applies there and excludes them (decision SB-2 of 2026-11-29). Decisions: `references/search-2026-11-16/sensitivity-2027.csv`.

### Result of the full-text assessment

Full texts assessed from 2026-11-23 to 2026-11-29. Decisions per record: `references/search-2026-11-16/full-text-assessment.csv`.

| Stage | Count |
| --- | --- |
| Full texts assessed | 27 |
| Full text not accessible through UC3M (exclusion criterion 3: R26, ASME; R31 and R38, AIAA) | 3 |
| Full texts excluded after reading | 5 |
| of which inclusion criterion 1 (R42, 3D CAD geometry; R46) | 2 |
| of which exclusion criterion 1 (R15, no demonstration on a set of artifacts) | 1 |
| of which inclusion criterion 2 (R13, R34: generation without validation of the generated artifacts, under the reading fixed on 2026-11-29) | 2 |
| Not assessed within the time box (R12, sixth doubt beyond the ceiling of 5 second readings) | 1 |
| Works included | 18 |
| of which verdict Strong / Adequate / Weak | 3 / 8 / 7 |

How the assessment was done, as applied:

- One reader per text, from the split of `phase-1/full-text/assignment.md` (9 texts per member). Elio Bonnenfant read 7 of his 9 texts; the full texts of the other 2 (R31 and R38, AIAA) were searched by Ferdinand Lacroix and not found.
- Generative AI: the members read the articles on the PDF and wrote their notes; Gemini (Google) and Claude (Anthropic) then reworded and summarised the notes and proposed additions. Publisher abstracts and short excerpts were given to AI.
- Doubts: 6 texts ended in doubt after the first reading. Five were read a second time by another member (R14, R15, R20, R25, R49); R12, the sixth, is reported as not assessed within the time box.
- Verdicts follow the scale of the quality criteria below; a text without any quantitative result is Weak at most.

Deviations from the protocol:

- Minutes are estimated per category, not measured; 16 of the 27 texts exceeded the 15-minute limit of the protocol.
- The protocol required the second reader to decide before reading the first sheet. In practice the second readers had seen the first decisions: the second readings were not blind.
- The protocol required the two readers to decide together in case of disagreement. R14 and R15, and the verdict of R25, were instead arbitrated by the third member from the two sheets (R14 and R25 by Séléné Colle Conte, R15 by Elio Bonnenfant), who could open the PDF on the cited page only.
- The rule on AI services (no PDF and no full text) was specified on 2026-11-28, after the use described above.
- The verdicts of the 12 candidates of other methods were decided by the three members together, not by each reader alone.
- The candidates of other methods were first left unassessed except OM1; they were assessed on 2026-11-29 (decision A4-OM). The reading of inclusion criterion 2 for "generation of artifacts with validation" was written down on that day, after their full texts: the validation must bear on the generated artifact and be done by a parser, rules or a tool; a comparison with a reference (similarity, F1, LLM-as-a-judge) is not a validation. It was then applied to the 27 database records: it changed R13 and R34 from include to exclude; R27 stays included, since its generated requirements pass rule-based tests.

### Works found by other methods

| Id | Work or tool | Origin | Decision | Verdict |
| --- | --- | --- | --- | --- |
| OM1 | E. Cibrián, J. Olivert-Iserte, J. Llorens, J. M. Álvarez-Rodríguez, "An agent-based approach for the automatic generation of valid SysMLv2 Models in industrial contexts", *Computers in Industry*, vol. 172, 104350, 2025, doi: [10.1016/j.compind.2025.104350](https://doi.org/10.1016/j.compind.2025.104350) | Candidate list of 2026-10-29 | include | Adequate |
| T1 | OSLC Core 3.0, Requirements Management 2.1 and Quality Management 2.1, OASIS Standards (2021, 2021, 2022) | Tool list below | tool, not screened by the criteria | Strong |

The 24 other candidates of 2026-10-29 that the databases do not return were assessed with the same criteria (decision A4-OM of 2026-11-29). Title and abstract, by Ferdinand Lacroix: 12 excluded (exclusion criterion 1: 5; inclusion criterion 1: 6; inclusion criterion 3: 1) and 12 included; a 20 % sample (5 records, seed 20261129) screened by Séléné Colle Conte gave the same decision on 5 of 5 (`screening-sample.csv`; her criteria were not recorded). Full text: 4 excluded (inclusion criterion 2: C11, C19, C22; exclusion criterion 2: C27) and 8 included. Decisions per record: `references/other-methods-2026-10-29/`.

| Id | Work | Venue | Verdict |
| --- | --- | --- | --- |
| OM2 (C03) | Fuchß et al. (2025), LiSSA, traceability link recovery with RAG | ICSE 2025 | Strong |
| OM3 (C14) | Hey et al. (2025), requirements traceability link recovery with RAG | REFSQ 2025 | Adequate |
| OM4 (C15) | Ali, Naganathan and Bork (2024), requirements-to-code traceability with RAG and a knowledge-graph index | ER 2024 | Adequate |
| OM5 (C16) | Esho et al. (2026), SysML modeling through the Cameo API with RAG | *Systems Engineering* | Weak |
| OM6 (C18) | Apvrille and Sultan (2024), SysML generation checked by TTool rules | MODELSWARD 2024 | Adequate |
| OM7 (C20) | Wang et al. (2025), SysML behaviour models with model-checking rules | Internetware 2025 | Adequate |
| OM8 (C21) | Stein et al. (2026), SysML v2 generation validated by import in Cameo | *AI* (MDPI) | Adequate |
| OM9 (C25) | Longshore, Bell and Madachy (2024), creating, modifying and querying SysML v2 models | NPS Acquisition Research Symposium | Weak |

### Snowballing and web search of 2026-11-30

One level of backward and forward snowballing [M2] from the 8 selected works (T1 has no reference list), stopped after the first screening (decision SB-STOP), resumed (SB-GO) and closed for this version on 2026-11-30 (SB-DONE). Backward: about 354 references read (R25 35, R28 14, R35 21, R14 47, R51 58, OM1 about 71, R36 51, OM2 57). Forward: 134 citing works listed by OpenAlex (consulted on 2026-11-29) and 15 seen only in Google Scholar, collected by Ferdinand Lacroix. Of the 164 records noted on the title, 11 already known to the review and 5 internal duplicates were removed, which leaves 148 records (SB001 to SB148). A web search of 2026-11-30 found 4 other candidates (WEB01 to WEB04), counted apart.

Rules of the snowballing:

- SB-1, fixed before any full text: a work rated Strong at full text is added to the selection, at most 2 in all; it replaces none of the 8.
- SB-2: inclusion criterion 3 is read on the year of the volume, as for the databases. A work online in 2026 in a volume dated 2027 is excluded.
- SB-4: exclusion criterion 4 (code only) does not exclude a work that links requirements or documentation to code, as OM2 does.
- SB-5: a non-generative encoder (BERT, NoRBERT, SimCSE, embedding models alone) is not a large language model for inclusion criterion 1; a work that combines an encoder and a language model passes through the language model.
- SB-6: an included work that brings a point absent from the 8 selected works is a context work: cited in the discussion, not selected, not ranked.

How it was done:

- The 148 records were screened on title and abstract by Claude (Anthropic); the members re-read its decisions (information and reasons). A 20 % sample (27 records, seed 20261129) was screened blind by a second AI, independent of the first, instead of a member, for lack of time.
- Claude proposed a decision and a verdict for each record kept after the screening and for the 4 web search records. The members checked these proposals.
- 13 records on which Claude's proposal left a doubt were read in full by a member: mostly whether the work could be rated Strong (the 11 works closest to Strong), and for SB129 and SB141 whether it should be included. The member decided the inclusion and the verdict with the definitions of the protocol; these readings are not blind (the members had Claude's proposal):

| Id | Reader | Decision | Verdict |
| --- | --- | --- | --- |
| SB129 | Séléné Colle Conte | Excluded (inclusion criterion 2) | |
| SB141 | Séléné Colle Conte | Included | Weak |
| SB147 | Séléné Colle Conte | Included | Adequate |
| SB119 | Séléné Colle Conte | Included | Adequate |
| SB058 | Séléné Colle Conte | Included | Adequate |
| SB106 | Séléné Colle Conte | Included | Adequate |
| SB137 | Séléné Colle Conte | Included | Weak |
| SB134 | Ferdinand Lacroix | Included | Adequate |
| SB115 | Ferdinand Lacroix | Included | Adequate |
| SB015 | Ferdinand Lacroix | Included | Weak |
| SB097 | Ferdinand Lacroix | Included | Adequate |
| SB136 | Ferdinand Lacroix | Included | Adequate |
| SB116 | Ferdinand Lacroix | Excluded (inclusion criterion 3, volume dated 2027) | |

- For the other records, the decision and the verdict are those proposed by Claude and checked by the members, without a full reading by a member. They are provisional: the full-text assessment of these records is left for a version 2 of this review. The 44 works included in this way (43 of the snowballing and WEB04) have the verdicts 23 Adequate and 21 Weak, none Strong. According to Claude's sheets, 40 of them answer the three reading points (a) to (c) and 4 answer two; 25 bring a point absent from the 8 selected works (SB-6), for example agentic exploration instead of a fixed top-k retrieval, measuring whether the context, the tools or the prompt really help, evaluating the citations of grounded answers, formal verification as an oracle of a generated model, or requirements-to-tests traceability and coverage gaps; the 19 others repeat a point already covered, most often traceability by retrieval-augmented generation as in OM2 (7) or generation validated by a grammar as in OM1 (4).

| Stage | Count |
| --- | --- |
| Records screened (title and abstract) | 148 |
| Records excluded | 80 |
| of which inclusion criterion 1 / exclusion criterion 1 / exclusion criterion 3 / inclusion criterion 2 / inclusion criterion 3 / exclusion criterion 4 | 29 / 24 / 11 / 8 / 7 / 1 |
| Records kept (24 flagged as doubtful), and 2 excluded on the title alone kept after the second screening (SB004, SB041) | 70 |
| Full text not retrieved (SB118, SB004; exclusion criterion 3) | 2 |
| Records read in full by a member | 13 |
| of which included: Strong / Adequate / Weak | 0 / 8 / 3 |
| of which excluded (SB129, SB116) | 2 |
| Records with a provisional decision and verdict (proposed by Claude, checked by the members) | 55 |
| of which included: Strong / Adequate / Weak | 0 / 23 / 20 |
| of which excluded (inclusion criterion 1: 3; inclusion criterion 2: 3; exclusion criterion 1: 4; inclusion criterion 3: 2) | 12 |
| Works added to the selection (SB-1) | 0 |

Web search of 2026-11-30: 4 candidates, all with a provisional decision; 3 excluded (inclusion criterion 1: 2, of which WEB01 under SB-5; exclusion criterion 1: 1); 1 included (WEB04, Weak); 0 added to the selection.

Second screening, decisions in two classes (kept, or excluded):

| | Second screening: keep | Second screening: exclude |
| --- | --- | --- |
| First screening: keep | 9 | 2 |
| First screening: exclude | 4 | 12 |

Observed agreement 0.778, expected agreement 0.503, Cohen's kappa 0.55 [M5]; in three classes (include, doubt, exclude), 0.704 and 0.51. Of the 6 disagreements, SB004 and SB041, excluded by the first screening on the title alone, were kept (SB004 not retrieved, SB041 excluded); the decision of the first screening was kept for SB006 and SB031; SB062 and SB099 were excluded later. This agreement is between two AI screenings.

Result: no work is added. SB-1 requires a verdict Strong at full text; none of the 13 records read in full by a member was rated Strong, and none of the provisional verdicts is Strong. The selection stays the 8 works and the tool T1. Under SB-6, 31 included works (30 of the snowballing and WEB04) are context works; the point that each one adds to the 8 is listed in `complements-sb6.csv` of the snowballing dossier, a working file of the team that is not published.

Deviations from the protocol, for the snowballing:

- The first screening was made by an AI and re-read by the members; the second screening of the sample was made by a second AI, not by a member. Abstracts were read in OpenAlex, on arXiv or on publisher pages; when none was found, the decision rests on the title.
- Google Scholar refuses automated access: the citing works come from OpenAlex. The Google Scholar lists of R14, R36, OM1 and OM2, collected by hand by Ferdinand Lacroix, were compared with OpenAlex on 2026-11-30 and the 15 citing works seen only there were added (SB134 to SB148).
- 7 references of OM1 could not be found and are excluded under exclusion criterion 3; 2 incomplete references of OM1 match works cited by R36 and were merged with them.
- Bachelor and master theses are excluded by no criterion and were kept.
- The protocol has every kept record read in full and graded by its reader (steps 3 and 4). Only 13 were read in full by a member; for the 55 others, the decision and the verdict proposed by Claude were checked by the members without a full reading, and the check was not recorded work by work. Their full-text assessment is left for a version 2. SB141 was read in part (pages 403 to 406 and 410 to 411).
- The 10 sheets of the members on the works closest to Strong were corrected by the team after a check of their figures by the AI: they are not independent blind readings. A verdict rule added by mistake to the header of these sheets (Weak in case of a major bias, a data leak or an inconclusive validation) was removed and the verdicts judged again with the definition of the protocol: SB119, SB115 and SB136 go from Weak to Adequate.
- Quality criteria: citations (Google Scholar, Scopus) and venue quality were read by Ferdinand Lacroix and Séléné Colle Conte for the 11 works closest to Strong (the 10 read in full by members and SB116); for the other included works, the Scopus citations only, in a grouped search.
- SB-4 was applied from the screening but written after it; SB-5 was written after the screening; SB-6 was written after the verdicts were known, which is a deviation from SB-1 (PRISMA 2020, item 24c).

### Selection flow (PRISMA 2020)

| Stage | Databases (IEEE Xplore, Scopus) | Other methods: candidate list of 2026-10-29 | Other methods: snowballing, one level | Other methods: web search of 2026-11-30 |
| --- | --- | --- | --- | --- |
| Records identified | 64 (IEEE Xplore 14, Scopus 50) | 25 not returned by the databases (OM1 and 24 others) | 164 noted on the title (about 354 references, 149 citing works) | 4 |
| Duplicates removed | 11 | 0 | 16 (11 already known, 5 internal) | 0 |
| Records screened (title and abstract) | 53 | 24 (OM1 assessed directly on full text) | 148 | 0 |
| Records excluded | 26 | 12 | 80 | 0 |
| Reports sought for retrieval | 27 | 13 (12 and OM1) | 70 | 4 |
| Reports not retrieved (exclusion criterion 3) | 3 | 0 | 2 (SB118, SB004) | 0 |
| Reports assessed (full text) | 24 | 13 | 13 read in full by a member; 55 provisional (version 2) | 4 provisional (version 2) |
| Reports excluded, with reasons | 5 (inclusion criterion 1: 2; inclusion criterion 2: 2; exclusion criterion 1: 1) | 4 (inclusion criterion 2: 3; exclusion criterion 2: 1) | 14 (inclusion criterion 1: 3; inclusion criterion 2: 4; exclusion criterion 1: 4; inclusion criterion 3: 3), of which 12 provisional | 3 provisional (inclusion criterion 1: 2; exclusion criterion 1: 1) |
| Not assessed within the time box | 1 | 0 | 0 | 0 |
| Works included | 18 | 9 (OM1 to OM9) | 54 (11 read in full by a member, 43 provisional) | 1 (provisional) |
| Tools (not screened by the criteria) | | 1 (T1, OSLC) | | |
| Works selected | 6 | 3 (OM1, OM2, T1) | 0 | 0 |

### Selection of the works

Six works from the database search, ranked by the rule of the protocol (verdict, then reading points answered, then year), cut without a tie; one work and one tool from other methods (decision A4-SEL of 2026-11-28). The slot for one work from other methods was decided on 2026-11-28, after the verdicts of the database records; at that date OM1 was the only candidate of other methods assessed. Under decision A4-OM, each candidate of other methods rated Strong at full text is added, at most 2: OM2 is added, for 9 works in all. The snowballing and the web search of 2026-11-30 add none (SB-1: no work rated Strong). The other included works stay in the flow as included.

| Rank | Id | Work | Origin | Type | Citations: Google Scholar (date read); Scopus (read 2026-11-29) | Venue quality (source, year of the ranking, date read) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | R25 | Nyambe et al. (2026), *Future Internet* | Scopus | Journal article | 0 (2026-11-28); 0. Published 2026-09-24 | SJR 2025 (scimagojr.com, 2026-11-28): Q1, Computer Networks and Communications | Strong |
| 2 | R28 | Ferreira et al. (2026), SIMULTECH 2026 | Scopus | Conference paper | 2 (2026-11-28); 1 | ICORE2026: C (SIMULTECH, portal.core.edu.au, 2026-11-29); SJR 2025: 0.156, no quartile (conference proceedings) | Strong |
| 3 | R36 | Quast et al. (2026), *Systems* | Scopus | Journal article | 7 (2026-11-29; a duplicate entry is not counted); 6 | SJR 2025 (scimagojr.com, 2026-11-29): Q2, best quartile | Strong |
| 4 | R14 | Huang, Fung and DeLaurentis (2026), *Systems Engineering* | Scopus | Journal article | 12 (2026-11-28); 5 | SJR 2025 (scimagojr.com, 2026-11-28): Q2, best quartile | Adequate |
| 5 | R35 | Rahn, Majumder and Kirchner (2026), *Proceedings of the Design Society* | Scopus | Conference paper | 0 (2026-11-29); 0 | SJR 2025 (scimagojr.com, 2026-11-28): 0.343, no quartile (conference proceedings); conference DESIGN 2026, not found in ICORE2026 (search on the acronym DESIGN, portal.core.edu.au, 2026-11-29) | Adequate |
| 6 | R51 | May et al. (2026), IEEE ISSE 2026 | IEEE Xplore | Conference paper | 0 (2026-11-29); not indexed in Scopus | Not ranked by CORE (ICORE2026, portal.core.edu.au, 2026-11-29); SJR lists ISSE for the 2015 to 2018 editions only | Adequate |
| | OM1 | Cibrián et al. (2025), *Computers in Industry* | Other method | Journal article | 46 (2026-11-29); 25 | SJR 2025 (scimagojr.com, 2026-11-29): Q1, Engineering (miscellaneous) | Adequate |
| | OM2 | Fuchß et al. (2025), ICSE 2025 | Other method | Conference paper | 88 (2026-11-29); 41 | ICORE2026: A* (ICSE, portal.core.edu.au, 2026-11-29) | Strong |
| | T1 | OSLC Core 3.0, RM 2.1, QM 2.1 (OASIS) | Other method | Open standard | Not applicable | OASIS Standard (status read on the specifications, 2026-11-29) | Strong |

The 3 closest works, read in full: see [Closest works](#closest-works-read-in-full-plan-step-a5).

### Comparison of the selected works

Each cell comes from the reading sheets or the reading notes of the members who read the work (the source of each cell is listed in the pull request that added this table). Reading points: (a) artifacts and standards, (b) grounding, (c) evaluation.

| Id | Work | Origin | Approach | Standards (a) | Grounding (b) | Evaluation and reference of comparison (c) | Limitation with respect to our problem | Reference | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R25 | Nyambe et al. (2026), *Future Internet* | Scopus | MBSE reference architecture for SBOM governance: build, vulnerability and deployment data in an OWL 2 knowledge graph, with GraphRAG advisory support by a local LLM | SysML, OWL 2, RDF, SHACL, SPARQL, SPDX | Evidence retrieved by fixed SPARQL templates and given to the LLM, which must cite it; deterministic rules stay authoritative | 80 component and vulnerability cases labelled by the authors, 7 configurations including the same LLM without the graph: with the graph 80.0 % exact agreement and 100 % cited answers, without it 6.25 %; no gain over the rule-based baseline | The graph links software components and vulnerabilities to functions, not requirements, models and tests; fixed query templates; the configuration without the graph also lacked the decisive evidence | [10.3390/fi18100506](https://doi.org/10.3390/fi18100506) | Strong |
| R28 | Ferreira et al. (2026), SIMULTECH 2026 | Scopus | Neuro-symbolic orchestrator: the LLM answers the questions of a Prolog reasoner backed by an ontology, to produce specifications of verification experiments and Modelica simulation models | OML (OWL 2 DL), Modelica, UML | Each answer of the LLM is checked against the formal constraints of the ontology before it is accepted; abstention ("NO ANSWER") and human validation before model transformation | 3 electrical case studies, 7 prompt variants run 10 times, 4 LLMs; F1 from 0.52 to 1.00 depending on the case and the prompt | Generates experiment specifications, not answers over a digital thread; no comparison with the LLM without the reasoner; 3 laboratory cases; ontology and rules written by hand | [10.5220/0015234400004094](https://doi.org/10.5220/0015234400004094) | Strong |
| R36 | Quast et al. (2026), *Systems* | Scopus | SysML v2 architecture parsed into a Neo4j graph; a supervisor agent and a query agent answer questions in natural language | SysML v2, property graph (Neo4j, Cypher) | Entities resolved by semantic search over the graph nodes, then Cypher queries written by the query agent | 100 hand-written questions on one synthetic model, 4 LLMs; best overall accuracy 93 % (Gemini 2.5 Flash); no baseline without the graph | No baseline without the graph; one synthetic model; read-only; no requirements-to-test links | [10.3390/systems14010083](https://doi.org/10.3390/systems14010083) | Strong |
| R14 | Huang, Fung and DeLaurentis (2026), *Systems Engineering* | Scopus | GraphRAG for a system of systems: an LLM extracts entities and relations from project and regulatory documents into a hierarchical knowledge graph, linked to a SysML requirements diagram | SysML (Genesys), MBSE, DoDAF | Local search over the graph by embeddings; source texts given to the LLM, which must cite source, entity and relation identifiers | NASA ULI S2A2 urban air mobility case, 4 scenarios: entropy reduced by 17.6 % and 27.1 %; GPT-4 as judge against plain RAG: comprehensiveness 0.85 against 0.80, diversity 0.92 against 0.81, empowerment 0.84 against 0.85 | Graph extracted from text by the LLM, not from authoritative links; entity alignment imperfect without a domain ontology; the SysML link is not measured; judge LLM without ground truth | [10.1002/sys.70012](https://doi.org/10.1002/sys.70012) | Adequate |
| R35 | Rahn, Majumder and Kirchner (2026), *Proceedings of the Design Society* | Scopus | OPM model of a hydraulic press loaded into a Neo4j graph; a local LLM answers questions from facts retrieved by deterministic queries, and requirements are checked by rule against the values of the graph | OPM (ISO 19450), Neo4j and Cypher; requirement quality after INCOSE and ISO/IEC 29148 | Terms matched to the graph by exact match and embeddings, shortest paths read with Cypher, facts written as sentences before the LLM composes the answer; requirement checks are deterministic, with a 10 % tolerance | Proof of concept on one case: five examples, all 100 nodes retrievable by at least one wording, opinion of four doctoral researchers reported without figures; no baseline | OPM instead of SysML v2; no test artifacts; one case with proxy data; no measured comparison | [10.1017/pds.2026.10643](https://doi.org/10.1017/pds.2026.10643) | Adequate |
| R51 | May et al. (2026), IEEE ISSE 2026 | IEEE Xplore | Generation of satisfy relationships between requirements and model elements: an LLM narrows the scope of the model graph, candidates are retrieved by semantic search and an LLM picks one element or none | SysML v2 textual notation, motego modelling method, typed property graph | Subgraph of the typed model graph with embeddings, retrieval by semantic search; the user accepts each relationship before it is written, and duplicates are checked | 98 requirements, 5 runs, ground truth fixed by domain experts: recall 0.8529 and accuracy 0.8735 on average; no comparison with a lexical method or a manual process | Produces the satisfies links that our graph takes as given; one model and one modelling method; no baseline; human validation kept necessary | [10.1109/ISSE70179.2026.11763126](https://doi.org/10.1109/ISSE70179.2026.11763126) | Adequate |
| OM1 | Cibrián et al. (2025), *Computers in Industry* | Other method | Agent that retrieves official SysML v2 examples, generates a model and repairs it until the official grammar accepts it | SysML v2 (official ANTLR grammar) | Retrieval of example models; the generated model is validated by the official parser and repaired in a loop | 20 hand-written prompts, 5 configurations including the plain LLM: syntactic validity 100 % against 0 % for the plain LLMs; quality 2.5 of 3, one rater | Model generated from one prompt, not linked to requirements or tests; validity measured as parseability; one rater | [10.1016/j.compind.2025.104350](https://doi.org/10.1016/j.compind.2025.104350) | Adequate |
| OM2 | Fuchß et al. (2025), ICSE 2025 | Other method | LiSSA: traceability link recovery by retrieval-augmented generation, candidates retrieved by embeddings then classified by an LLM | Requirements, documentation, Java code, UML component models (EMF); no SysML, ReqIF or OSLC | Retrieval over text in a vector store; no graph, no parser | 3 tasks on public benchmarks against VSM, LSI, FTLR, ArDoCo and others (precision, recall, F1, F2, Wilcoxon tests): requirements to code F1 0.322 against 0.303; no gain over ArDoCo on architecture models | Flat text retrieval breaks on large projects; UML component models only, no SysML; F1 too low for full automation | [10.1109/ICSE55347.2025.00186](https://doi.org/10.1109/ICSE55347.2025.00186) | Strong |
| T1 | OSLC Core 3.0, RM 2.1, QM 2.1 (OASIS) | Other method | Linked-data integration of lifecycle tools: each artifact has a URI and each link is an RDF triple, possibly across tools | OSLC Core, RM, QM; W3C RDF and Linked Data Platform; Resource Shapes or SHACL | Not applicable (no LLM); typed links such as `validatesRequirement` and `reportsOnTestCase` | Open standard, no quantitative evaluation; implementations named in the INCOSE IS 2023 tutorial (IBM ELM, Polarion, Jira, Eclipse Lyo) and the Saab Aeronautics case | No natural-language access and no reasoning over the thread; deliberately simple query capability | [OSLC Core 3.0](https://docs.oasis-open-projects.org/oslc-op/core/v3.0/os/oslc-core.html) | Strong |
| This project | `digital-thread-copilot` | | Copilot over an RDF graph of requirements, SysML v2 model, test cases and results of the GPCA infusion pump | SysML v2, ReqIF 1.2, OWL 2, SHACL, SPARQL, OSLC RM and QM, JUnit XML | LLM restricted to deterministic tools on the graph (search, trace, impact, test execution, coverage gaps); every cited identifier is checked | 20 reference questions: recall, precision and hallucination rate against the same LLM given all the artifacts as text, paired test | Small case study: the reference configuration may perform well | This repository | |

### Threats to validity

- The selection rule for the candidates of other methods (A4-OM) was fixed after their title and abstract screening, knowing which 12 candidates were included, but before their full texts were read.
- The second readings were not blind: a second reader who had seen the first decision may have been influenced by it. The 5 second readings and the 3 arbitrations (R14, R15, verdict of R25) carry this risk.
- A close work was missed by both strings: Cibrián et al. (2025), found by other methods (OM1), is indexed in Scopus (query `DOI(10.1016/j.compind.2025.104350)`: 1 document on 2026-11-29), but string S2 combined with this DOI returns 0 document, and S2 without its third group (traceability, knowledge graph, impact analysis, question answering) returns 1. The third group, which targets question answering and traceability, excludes works on the generation of system models. This check was run on one record only; it adds no record to the flow.
- Two databases and two strings: relevant works indexed elsewhere are found only through other methods. Of the 11 works of the candidate list of 2026-10-29 included at full text, 2 were returned by the databases.
- The Scopus strings set no upper bound on the year, so records dated 2027 were returned and had to be excluded at screening. Two members read the full texts of the three records online in 2026 (R23, R24, R29) afterwards, for information only: R24 would be excluded (EC2); R23 and R29 would be included and rated Adequate, tied with R51 under the selection rule. The selection would not change.
- Recent field: many relevant works are preprints, which our quality criteria grade Weak.
- Screening mostly by one person; the 20 % double screening only estimates the agreement, and on a small sample Cohen's kappa is unstable.
- Refining the strings after seeing the number of results can bias the search towards expected works; every iteration is recorded for that reason.
- The candidate list of 2026-10-29 was seen before this protocol was written, which can bias the criteria.
- Citation counts and rankings are read on a given date and change.
- Only the sample of 11 records was screened without AI. The 42 other records were screened with an AI assistant and then verified by the members, to a varying depth. An inclusion made in error is caught at the full-text stage; an exclusion made in error is not, which is why the 7 exclusions that rest on a judgement were re-read.
- Snowballing and web search: only 13 records were read in full by a member; the decisions and verdicts of the 59 others are provisional, proposed by Claude and checked by the members without a full reading. A close work may have been underestimated; the selection does not depend on it, since no verdict is Strong. Their full-text assessment is left for a version 2.
- The second screening of the snowballing was made by a second AI: a kappa of 0.55 between two AI screenings is probably overestimated, and its blinding was imperfect.
- Inclusion criterion 3 read on the year of the volume (SB-2) excludes seven recent works online in 2026 in volumes dated 2027: R23, R29, SB112 and SB125 at screening, SB060, SB128 and SB116 later. The state of the art may miss recent works. SB128 is the journal extension of OM7: exclusion criterion 3 would normally keep it, but it is excluded under inclusion criterion 3, so OM7 stays as it is.
- Access: SB118 and SB004 were not found, SB141 was read in part, and 7 references of OM1 could not be found.
- Forward search: OpenAlex completed by hand with Google Scholar; recent citing works may be missing from both.
- Rules SB-4, SB-5 and SB-6 were written after they were applied or after the verdicts were known; the selection rule SB-1 was fixed before and did not change.

### Methodological references

Checked on 2026-11-16; rankings of M5 and M6 and Google Scholar count of M2 read on 2026-11-22. BibTeX entries: `docs/references.bib`.

| # | Reference | Type | Citations (source) | Venue quality | Verdict |
| --- | --- | --- | --- | --- | --- |
| M1 | M. J. Page et al., "The PRISMA 2020 statement: an updated guideline for reporting systematic reviews," *BMJ*, vol. 372, n71, 2021, doi: [10.1136/bmj.n71](https://doi.org/10.1136/bmj.n71) | Journal article, peer reviewed | 194 613 (Google Scholar), 87 502 (Crossref) | SJR 2025: Q1 | Strong |
| M2 | C. Wohlin, "Guidelines for snowballing in systematic literature studies and a replication in software engineering," in *Proc. 18th Int. Conf. Evaluation and Assessment in Software Engineering (EASE '14)*, 2014, pp. 1-10, doi: [10.1145/2601248.2601268](https://doi.org/10.1145/2601248.2601268) | Conference paper | 7 847 (Google Scholar), 2 880 (Crossref) | ICORE2026: A | Strong |
| M3 | B. Kitchenham and S. Charters, "Guidelines for performing systematic literature reviews in software engineering," version 2.3, Keele University and University of Durham, EBSE Tech. Rep. EBSE-2007-01, Jul. 2007. [Online]. Available: <https://www.elsevier.com/__data/promis_misc/525444systematicreviewsguide.pdf> | Technical report, not peer reviewed | Not in Crossref | Not applicable | Adequate |
| M4 | B. A. Kitchenham, D. Budgen, and P. Brereton, *Evidence-Based Software Engineering and Systematic Reviews*. Boca Raton, FL, USA: CRC Press, 2016, ISBN 978-1-4822-2866-3 (electronic edition; the print edition is dated November 2015 by booksellers) | Book | Not applicable | Not applicable | Adequate |
| M5 | J. Cohen, "A coefficient of agreement for nominal scales," *Educational and Psychological Measurement*, vol. 20, no. 1, pp. 37-46, 1960, doi: [10.1177/001316446002000104](https://doi.org/10.1177/001316446002000104) | Journal article | 32 214 (Crossref) | SJR 2025: Q1 | Strong |
| M6 | T. B. Brown et al., "Language models are few-shot learners," in *Advances in Neural Information Processing Systems 33 (NeurIPS 2020)*, 2020, pp. 1877-1901, arXiv: [2005.14165](https://arxiv.org/abs/2005.14165) | Conference paper | Not in Crossref | ICORE2026: A* | Strong |

## Quality criteria

Each work is assessed with the group's bibliography rule: citation count (Google Scholar, and Scopus where the work is indexed, with the date read; Crossref and Google Scholar for the methodological references), venue quality (SJR quartile for journals, CORE rank for conferences), type of publication (peer-reviewed or preprint) and relevance to our problem. Verdict scale: **Strong** (can support an architecture decision), **Adequate** (complement or example), **Weak** (context only, never alone).


## Closest works (read in full, plan step A5)

The 3 closest works are taken among the selected works, by closeness of their task to ours, not by verdict. R36 and OM1 were already the closest works named on this page before the search, and both are among the 8. R25 was added as the only selected work that compares the same model with and without graph evidence, which is our primary criterion. R28, also Strong, was not chosen: it validates LLM answers against an ontology for the design of engineering experiments, a task further from ours.

| Id | Work | Approach | Standards | Limitation with respect to our problem | Reference | Reading note |
| --- | --- | --- | --- | --- | --- | --- |
| R36 | Quast, Jacobs, Dehn, Höpfner (2026). *Enabling Humans and AI Systems to Retrieve Information from System Architectures in Model-Based Systems Engineering*. Systems 14(1):83 | SysML v2 architecture parsed into a Neo4j graph; a supervisor agent resolves entities by semantic search and a query agent writes Cypher queries; 100 hand-written questions | SysML v2, property graph (Neo4j, Cypher) | No baseline without the graph; one synthetic model; read-only; no requirements-to-test links | [10.3390/systems14010083](https://doi.org/10.3390/systems14010083) | [R36](../reading-notes/R36.md) |
| OM1 | Cibrián, Olivert-Iserte, Llorens, Álvarez-Rodríguez (2025). *An agent-based approach for the automatic generation of valid SysMLv2 Models in industrial contexts*. Computers in Industry 172:104350 | Agent that retrieves official SysML v2 examples and repairs the generated model until the official grammar accepts it; 20 prompts, baselines and ablations | SysML v2 (official ANTLR grammar) | Model generated from one prompt, not linked to requirements or tests; validity measured as parseability; one rater | [10.1016/j.compind.2025.104350](https://doi.org/10.1016/j.compind.2025.104350) | [OM1](../reading-notes/OM1.md) |
| R25 | Nyambe, Rudder, Rayno, Daily (2026). *A Model-Based Reference Architecture Toward Trustworthy AI-Assisted SBOM Lifecycle Governance in Safety-Critical Cyber–Physical Systems*. Future Internet 18(10):506 | OWL 2 knowledge graph validated with SHACL; evidence retrieved by SPARQL is given to a local LLM that must cite it; 80 cases, 7 configurations including the same LLM without the graph | SysML, OWL 2, RDF, SHACL, SPARQL, SPDX | The graph links software components and vulnerabilities to functions, not requirements, models and tests; fixed query templates; the configuration without the graph also lacked the decisive evidence | [10.3390/fi18100506](https://doi.org/10.3390/fi18100506) | [R25](../reading-notes/R25.md) |

## Tools and industrial or open-source solutions

| # | Tool | Approach | Standards | Limitation with respect to our problem | Reference |
| --- | --- | --- | --- | --- | --- |
| T1 | OSLC (Open Services for Lifecycle Collaboration) | Linked-data integration of lifecycle tools; each artifact has a URI and links across tools form the digital thread | OSLC RM, QM, AM; W3C RDF | Integration standard, no natural-language access or reasoning | [Digital Threads with OSLC, INCOSE IS 2023 tutorial](https://open-services.net/files/2023/Tutorial_-_Digital_Threads_with_OSLC.pdf) |
| T2 | Syndeia (Intercax) | Commercial digital thread platform federating SysML, PLM and ALM data into a connected graph with query services | SysML, REST APIs | No conversational or generative AI layer | [Syndeia documentation](https://intercax.atlassian.net/wiki/spaces/SYN36/overview) |
| T3 | IBM DOORS Next Requirements AI assistant | RAG-style assistant answering questions on a requirements module (watsonx.ai demonstrator) | OSLC (IBM ELM) | Limited to the text of one requirements module, no graph traversal across models and tests | [IBM community post, 2025](https://community.ibm.com/community/user/sustainability/blogs/daniel-moul/2025/02/13/requirements-ai-assistant-for-doors-next) |
| T4 | Microsoft GraphRAG | Open-source pipeline that builds an entity graph from text with an LLM and answers global questions | None specific | Graph extracted from text by the LLM, not from authoritative engineering links | [graphrag on PyPI](https://pypi.org/p/graphrag), [paper](https://arxiv.org/abs/2404.16130) |
| T5 | SysML v2 Pilot Implementation (OMG Systems Modeling Community) | Reference parser and tooling for the SysML v2 textual notation | SysML v2, KerML | Modeling tool only, no traceability analysis | [GitHub](https://github.com/Systems-Modeling/SysML-v2-Pilot-Implementation) |
| T6 | GitHub Copilot SDK | Embeddable agent runtime with custom tools (public preview, April 2026) | None specific | Generic agent runtime, no engineering knowledge | [GitHub changelog](https://github.blog/changelog/2026-04-02-copilot-sdk-in-public-preview/) |

## Positioning

Among the 9 selected works, none combines the three elements of our proposal: (1) a digital thread linking requirements, a SysML v2 model and tests in a standards-based graph; (2) an LLM restricted to deterministic tools on that graph, with mandatory citations; (3) an evaluation against the same LLM given the artifacts as text, without graph or tools. R36 answers questions over a SysML v2 graph, without requirements-to-test links and without a baseline without the graph. R25 keeps deterministic graph evidence authoritative, makes the LLM cite it and compares the same model with and without graph evidence, but its graph links software components and vulnerabilities rather than requirements, models and tests. OSLC (T1) links lifecycle artifacts across tools without natural-language access. The snowballing and the web search of 2026-11-30 do not change this positioning: no work was rated Strong. None of the 13 works read in full by a member combines the three elements; Claude's sheets of the other works do not report one either.

## Annex. Candidate list of 2026-10-29

Prepared from a web search before the search protocol was fixed (AI usage, October 2026). It is kept because it is the source of the works found by other methods (OM1 to OM9). Quality data of this list are not given: they were not read on the source and are replaced by the assessment above.

| # | Reference | Outcome |
| --- | --- | --- |
| 1 | Quast, Jacobs, Dehn, Höpfner (2026). *Enabling Humans and AI Systems to Retrieve Information from System Architectures in MBSE*. Systems 14(1):83. [10.3390/systems14010083](https://doi.org/10.3390/systems14010083) | Returned by the search (R36); included; selected; read in full |
| 2 | Cibrián, Olivert-Iserte, Llorens, Álvarez-Rodríguez (2025). *An agent-based approach for the automatic generation of valid SysMLv2 models in industrial contexts*. Computers in Industry 172:104350. [10.1016/j.compind.2025.104350](https://doi.org/10.1016/j.compind.2025.104350) | Not returned by the search; assessed as OM1 (other methods); included; selected; read in full |
| 3 | Fuchß, Hey, Keim, Liu, Ewald, Thirolf, Koziolek (2025). *LiSSA: Toward Generic Traceability Link Recovery through Retrieval-Augmented Generation*. ICSE 2025, pp. 1396-1408. [10.1109/ICSE55347.2025.00186](https://doi.org/10.1109/ICSE55347.2025.00186) | Not returned by the search; included at full text as OM2, verdict Strong; selected (decision A4-OM) |
| 4 | Pan, Luo, Wang, Chen, Wang, Wu (2024). *Unifying Large Language Models and Knowledge Graphs: A Roadmap*. IEEE TKDE 36(7):3580-3599. [10.1109/TKDE.2024.3352100](https://doi.org/10.1109/TKDE.2024.3352100) | Not returned by the search; excluded on title and abstract (EC1) |
| 5 | Huang et al. (2025). *A Survey on Hallucination in Large Language Models*. ACM TOIS 43(2). [10.1145/3703155](https://doi.org/10.1145/3703155) | Not returned by the search; excluded on title and abstract (EC1) |
| 6 | Yao et al. (2023). *ReAct: Synergizing Reasoning and Acting in Language Models*. ICLR 2023. [iclr.cc](https://iclr.cc/virtual/2023/oral/12647) | Not returned by the search; excluded on title and abstract (IC1) |
| 7 | Lewis et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. NeurIPS 2020. [papers.nips.cc](https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html) | Not returned by the search; excluded on title and abstract (IC1) |
| 8 | Kwon, Monnier, Barbau, Bernstein (2020). *Enriching standards-based digital thread by fusing as-designed and as-inspected data using knowledge graphs*. Advanced Engineering Informatics 46:101102. [10.1016/j.aei.2020.101102](https://doi.org/10.1016/j.aei.2020.101102) | Not returned by the search; excluded on title and abstract (IC1) |
| 9 | Singh, Willcox (2018). *Engineering Design with Digital Thread*. AIAA Journal 56(11):4515-4528. [10.2514/1.J057255](https://doi.org/10.2514/1.J057255) | Not returned by the search; excluded on title and abstract (IC3) |
| 10 | Abdel-Aty, Negri (2024). *Conceptualizing the digital thread for smart manufacturing: a systematic literature review*. Journal of Intelligent Manufacturing 35:3629-3653. [10.1007/s10845-024-02407-1](https://doi.org/10.1007/s10845-024-02407-1) | Not returned by the search; excluded on title and abstract (EC1) |
| 11 | Topcu, Husain, Ofsa, Wach (2025). *Trust at Your Own Peril: ... Large Language Models to Generate Expert-Like Systems Engineering Artifacts and a Characterization of Failure Modes*. Systems Engineering 28(5). [10.1002/sys.21810](https://doi.org/10.1002/sys.21810) | Not returned by the search; excluded at full text (IC2) |
| 12 | Wu, Wang, Lu, Yan, Gong, Dong, Kiritsis (2025). *Digital thread in engineering: Concept, state of art, and enabling framework*. Advanced Engineering Informatics 65:103258. [10.1016/j.aei.2025.103258](https://doi.org/10.1016/j.aei.2025.103258) | Not returned by the search; excluded on title and abstract (EC1) |
| 13 | Cibrián, Olivert-Iserte, Díez-Fenoy, Mendieta, Llorens, Álvarez-Rodríguez (2025). *Ensuring Semantic Consistency in SysML v2 Models Through Metamodel-Driven Validation*. IEEE Access 13:121444-121457. [10.1109/ACCESS.2025.3587786](https://doi.org/10.1109/ACCESS.2025.3587786) | Not returned by the search; excluded on title and abstract (IC1) |
| 14 | Hey, Fuchß, Keim, Koziolek (2025). *Requirements Traceability Link Recovery via Retrieval-Augmented Generation*. REFSQ 2025, LNCS, pp. 381-397. [10.1007/978-3-031-88531-0_27](https://doi.org/10.1007/978-3-031-88531-0_27) | Not returned by the search; included at full text as OM3, verdict Adequate |
| 15 | Ali, Naganathan, Bork (2024). *Establishing Traceability Between Natural Language Requirements and Software Artifacts by Combining RAG and LLMs*. ER 2024, LNCS, pp. 295-314. [10.1007/978-3-031-75872-0_16](https://doi.org/10.1007/978-3-031-75872-0_16) | Not returned by the search; included at full text as OM4, verdict Adequate |
| 16 | Esho, Hoyt, Marshall, Gadewadikar (2026). *Artificial Intelligence Enabled Systems Engineering Modeling With Retrieval Augmented Generation*. Systems Engineering 29(3), pp. 444-457. [10.1002/sys.70032](https://doi.org/10.1002/sys.70032) | Not returned by the search; included at full text as OM5, verdict Weak |
| 17 | Wang, Wang, Zhang, Ma, Shao, Chang (2025). *Automated Identification and Representation of System Requirements Based on LLMs and Knowledge Graphs*. Applied Sciences 15(7):3502. [10.3390/app15073502](https://doi.org/10.3390/app15073502) | Returned by the search (R33); included; not selected |
| 18 | Apvrille, Sultan (2024). *System Architects Are not Alone Anymore: Automatic System Modeling with AI*. MODELSWARD 2024, pp. 27-38. [10.5220/0012320100003645](https://doi.org/10.5220/0012320100003645) | Not returned by the search; included at full text as OM6, verdict Adequate |
| 19 | Rafique, Shah, Dalecke, Grimm (2025). *Enhancing Model-Based Systems Engineering with Large Language Models*. INCOSE International Symposium 35(1). [10.1002/iis2.70067](https://doi.org/10.1002/iis2.70067) | Not returned by the search; excluded at full text (IC2) |
| 20 | Wang, Ge, Liu, Cao, Chen, Hu (2025). *Generating SysML Behavior Models via Large Language Models: an Empirical Study*. Internetware 2025, pp. 366-377. [10.1145/3755881.3755926](https://doi.org/10.1145/3755881.3755926) | Not returned by the search; included at full text as OM7, verdict Adequate |
| 21 | Stein et al. (2026). *Prompt-Strategy-Driven SysML-v2 Artefact Generation Using Large Language Models for MBSE*. AI (MDPI) 7(8):274. [10.3390/ai7080274](https://doi.org/10.3390/ai7080274) | Not returned by the search; included at full text as OM8, verdict Adequate |
| 22 | Jin et al. (2025). *A System Model Generation Benchmark from Natural Language Requirements* (SysMBench). [arXiv:2508.03215](https://arxiv.org/abs/2508.03215) | Not returned by the search; excluded at full text (IC2) |
| 23 | Edge et al. (2024). *From Local to Global: A GraphRAG Approach to Query-Focused Summarization*. Microsoft Research. [arXiv:2404.16130](https://arxiv.org/abs/2404.16130) | Not returned by the search; excluded on title and abstract (IC1) |
| 24 | Zadenoori, Dąbrowski, Alhoshan, Zhao, Ferrari (2025). *Large Language Models for Requirements Engineering: A Systematic Literature Review*. [arXiv:2509.11446](https://arxiv.org/abs/2509.11446) | Not returned by the search; excluded on title and abstract (EC1) |
| 25 | Longshore, Bell, Madachy (2024). *Leveraging Generative AI to Modify and Query MBSE Models*. NPS Acquisition Research Symposium, SYM-AM-24-048. [dair.nps.edu](https://dair.nps.edu/handle/123456789/5113) | Not returned by the search; included at full text as OM9, verdict Weak |
| 26 | Cibrián, Álvarez-Rodríguez, Mendieta, Llorens (2022). *Discovering traces between textual requirements and logical models in the functional design of Printed Circuit Boards*. IEEE ICPS 2022. [10.1109/ICPS51978.2022.9816910](https://doi.org/10.1109/ICPS51978.2022.9816910) | Not returned by the search; excluded on title and abstract (IC1) |
| 27 | Chethan (2026). *Semantic Graph Unification for Industrial Digital Threads*. [arXiv:2608.24918](https://arxiv.org/abs/2608.24918) | Not returned by the search; excluded at full text (EC2) |

## Annex. Index of identifiers

Every identifier of the review (R, C, OM, SB, WEB, T, M), cited on this page or not, is listed with its authors, title, year, venue, DOI or link and final decision on the page [Index of identifiers](identifiers.md) (decision SOA-IDX). Each mention of an identifier on this page links to its row there and shows the title on hover.
