# Provenance and licence of the GPCA case study sources

Plan step D1. This file records, for every source of the case study, where it comes from, what licence statement was found and how the project handles it. It is the reference for the sentence of the problem statement "original documents are linked, not copied, since no license is stated".

- Pages read on: 2026-11-17, by an AI assistant (Claude, Anthropic) through a web fetch tool that returns the text of a page. Read again on 2026-11-29 by the same means: S2, S10 and S11, unchanged; S1, searched for a licence or copyright statement, none found.
- Human check: each row was opened and confirmed by a member before the merge; the column "Checked by" gives the initials and the date.
- Archives: only the archives that the project uses (S3, S7) were opened, by a member, on his computer; they are not in the repository. The other archives and files (`.zip`, `.mdl`, `.ppsx`) were not opened.

## Rule applied

| Licence statement found | Handling | What the repository may contain |
| --- | --- | --- |
| None, or "all rights reserved" | Linked | The URL, the bibliographic reference, identifiers and section numbers of the source, and our own artifacts written in our own words. No file of the source and no verbatim requirement text. Short quotations (one sentence at most) are allowed with the reference, as in any academic work |
| Open licence (for example EPL 2.0, CC BY) | Linked, or copied with the licence notice and attribution that the licence requires | A copy only if a step needs it and the notice is kept next to the file |

"Derived" means an artifact written by the group from a linked source: the encoded requirements (step D2), the SysML v2 model (D3), the test cases (D4) and the reference traces (D5). Each derived artifact carries a `source` field (document and section, or requirement identifier of the source) and reformulates; it does not copy, and it quotes no sentence of the source.

## Sources

| ID | Source | URL | Publisher, date read on the page | Licence statement found | Handling | Used in | Checked by |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S1 | System Requirements: Generic Patient Controlled Analgesic (GPCA) System, A. Murugesan, S. Rayadurgam, M. Heimdahl, draft of 2013-10-16 | https://crisys.cs.umn.edu/downloads/gpca/SystemRequirements.pdf | University of Minnesota, Critical Systems Group | None stated in the document. Hosting page: "© 2015 Regents of the University of Minnesota. All rights reserved." | Linked; requirements derived (reworded, with the source identifier `REQ n` and section). Read by an AI assistant to check the derived texts of D2, never copied; no copy of the document in the repository | D2, D4, D5 || FL, 2026-11-29 (downloaded) |
| S2 | GPCA artifacts page (index of the downloads below) | https://crisys.cs.umn.edu/gpca.shtml | University of Minnesota; "Last modified on October 30, 2015" | "© 2015 Regents of the University of Minnesota. All rights reserved." No licence or terms of use for the downloads | Linked | References || FL, 2026-11-29 |
| S3 | System architectural model, AADL, version 2.0 (`AADL.zip`) | https://crisys.cs.umn.edu/downloads/gpca/AADL.zip | University of Minnesota | None on the page. Archive opened by a member on 2026-11-29: 13 `.aadl` packages, 2 `.imv` files, `ModelDocumentation.pdf` (draft 0.1, updated 2013-10-15, no licence statement). 12 packages carry "Copyright (c) 2013 University of Minnesota" with no licence; `Top_Level_Mode.aadl` carries "Copyright (c) 2011, Rockwell Collins" with a permissive notice (use, copy and distribute allowed if the notice is kept) | Linked; no file copied. SysML v2 logical model derived (written by the group, component names of the source cited) | D3 | FL, 2026-11-29 (archive opened locally) |
| S4 | System architectural model, version 1.0 (`ArchitecturalModels.zip`) | https://crisys.cs.umn.edu/downloads/gpca/ArchitecturalModels.zip | University of Minnesota | None on the page; archive not opened | Linked; not used | none || FL, 2026-11-29 (downloaded, not opened) |
| S5 | Software behavioural model, Simulink/Stateflow (`PCA_Pump_SoftwareModel.mdl`) and its readme (`SoftwareModelHelpFile.pdf`) | https://crisys.cs.umn.edu/downloads/gpca/PCA_Pump_SoftwareModel.mdl | University of Minnesota | None on the page; files not opened | Linked; not used (MATLAB licence needed to open the model) | none || FL, 2026-11-29 (downloaded) |
| S6 | Control system model (`ControlSystemModel.mdl`) | https://crisys.cs.umn.edu/downloads/gpca/ControlSystemModel.mdl | University of Minnesota | None on the page; file not opened | Linked; not used | none || FL, 2026-11-29 (downloaded) |
| S7 | Verification suite (`Verification.zip`) | https://crisys.cs.umn.edu/downloads/gpca/Verification.zip | University of Minnesota | None on the page. Archive opened by a member on 2026-11-29: `ReadMe.pdf` (tool set-up instructions, no licence statement), 2 parameter files and 17 Simulink models grouped by subsystem; no licence or copyright text found in the searchable files (the compressed `.slx` files could not be searched) | Linked; no file copied. Test cases derived (written by the group from the requirements of S1); only the file list and the readme were read | D4 | FL, 2026-11-29 (archive opened locally) |
| S8 | Generated C code (`GPCA_SW_Functional_Model_Code.zip`, `GPCA_SoftwareCode.zip`) | https://crisys.cs.umn.edu/downloads/gpca/GPCA_SW_Functional_Model_Code.zip | University of Minnesota | None on the page; archives not opened | Linked; not used | none || FL, 2026-11-29 (most recent code downloaded, not opened) |
| S9 | Project overview presentation (`CPS-PI-CompVer-presentation.ppsx`) | https://crisys.cs.umn.edu/downloads/gpca/CPS-PI-CompVer-presentation.ppsx | University of Minnesota | None on the page | Linked; not used | none || FL, 2026-11-29 (downloaded) |
| S10 | The Generic Infusion Pump (GIP) project, home page | https://rtg.cis.upenn.edu/gip-UPenn/ | University of Pennsylvania, PRECISE Center; no date read | No licence. Notice: "The information provided on this web page is for academic research purposes only", with no claim of completeness or correctness | Linked | References, context || FL, 2026-11-29: site not reachable by the member; row as read by the tool the same day |
| S11 | Generic Infusion Pump Hazard Analysis and Safety Requirements, Version 1.0, Technical Report MS-CIS-08-31, D. Arney, R. Jetley, P. Jones, I. Lee, A. Ray, O. Sokolsky, Y. Zhang, 2009-02-06 | https://repository.upenn.edu/cis_reports/893 (record); full text from https://repository.upenn.edu/entities/publication/29f423e7-1efe-47ca-b38d-d52b75705013 | University of Pennsylvania, ScholarlyCommons; publication date 2009-02-06 | Licence and rights fields of the record are empty. None stated in the document (read on 2026-11-29); the full text was obtained by a member on 2026-11-29 | Linked; hazards cited by their identifier only. Read by an AI assistant for D2, never copied | D2 (rationale of safety requirements), context || FL, 2026-11-29 (full text downloaded) |
| S12 | SysML v2 release repository (language libraries, example models) | https://github.com/systems-modeling/sysml-v2-release | Object Management Group, Systems Modeling community | `LICENSE` file: Eclipse Public License 2.0 for the libraries and models. The specification documents carry their own copyright terms | Linked; no file copied. Used as the language reference for D3 | D3 || FL, 2026-11-29 (`LICENSE` read: EPL 2.0) |

## Findings

1. Only one file of the GPCA sources states a licence that allows redistribution: `Top_Level_Mode.aadl` in S3 (Rockwell Collins, 2011, permissive notice). The project does not need it. Every other file carries "all rights reserved", a copyright notice without licence, or no statement; the University of Pennsylvania page limits the information to academic research. The handling is therefore "linked" for every GPCA source, and 0 file of a source is copied into this repository.
2. This project is academic coursework, which matches the purpose stated by the University of Pennsylvania page. That statement is a notice, not a licence: it does not allow republication.
3. The GPCA artifacts listed on the University of Minnesota page are a requirements document (PDF), AADL architectural models, Simulink/Stateflow models, a verification suite and generated C code. No SysML v2 model is listed, and the AADL archive (S3) contains none. This supports decision T15: the SysML v2 model of the pump is written by the group in D3.
4. The requirements document S1 is marked "DRAFT" and dated 2013-10-16. It numbers interfaces `I 1` to `I 11` and requirements `REQ 1` to `REQ 86` (chapters 4 and 5). The derived requirements of D2 cite these identifiers.
5. S1 and S11 were read by an AI assistant (Claude, Anthropic) to check the texts of D2 against them. They are case study sources, not research articles: the rule of the group on articles (no full text given to an AI) does not apply to them. The assistant writes our own wording only, and a member checks each derived text against the source.
6. Limit: the pages were read by a tool and checked once by a member, on the dates above. A statement shown only in an image would have been missed.

## How to cite

- A derived artifact names its source as `S<n>` of this table plus the location inside it, for example `S1, REQ 16, section 4.1.5`.
- The documentation links to the publisher's URL, never to a copy.
- If a publisher answers a licence request, add the date and the text of the answer here and revise the handling.

## Points closed on 2026-11-29

| Point | Result |
| --- | --- |
| Human confirmation of each row | Done by Ferdinand Lacroix for the 12 rows (column "Checked by"); S10 could not be reached by the member on that day |
| Archives used by the project (S3, S7) | Opened locally, not added to the repository; findings in rows S3 and S7 |
| Full text of S11 | Available from the publication page of the repository (URL in row S11) |
| Subpages of S10 | Not used by the project: no row added |
