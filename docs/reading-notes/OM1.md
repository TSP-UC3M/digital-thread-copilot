# Reading note OM1: Cibrián et al. (2025)

## Reader
Séléné Colle Conte, 2026-11-29

## Reference
Eduardo Cibrián, Jose Olivert-Iserte, Juan Llorens, Jose María Álvarez-Rodríguez (Universidad Carlos III de Madrid) (2025). "An agent-based approach for the automatic generation of valid SysMLv2 Models in industrial contexts". *Computers in Industry*, 172, article 104350, Elsevier (open access, CC BY-NC). DOI: 10.1016/j.compind.2025.104350 (p. 1). Note: the PDF gives the first author as "Eduardo Cibrián", without "Sánchez" (p. 1).

## Goal
Because standalone LLMs generate syntactically invalid or semantically inconsistent SysML v2 code, the authors propose an agent-based framework combining example retrieval and formal grammar validation to automatically synthesize valid SysML v2 models from natural language specifications in industrial MBSE workflows (pp. 1–2).

## Method
Implemented in LangChain as a Conversational ReAct loop with ConversationBufferMemory and OpenAI's GPT-4o-mini (T = 0.2; pp. 5–6, 8), the agent is formalized as a 5-tuple (P, G, A, R, V) aligned with Belief–Desire–Intention principles (pp. 4–5, Fig. 1). Its Context Engine encodes expert-written descriptions of 92 official OMG SysML v2 model examples into 384-dimensional SentenceTransformers embeddings and retrieves nearest exemplars via cosine similarity (pp. 6, 8), though the prompt specifies two models (k = 2, p. 6) while Fig. 2 illustrates k = 1 (p. 7). Three custom tools, SysML Generator, Syntax Validator, and SysML Fixer, run a closed self-correction loop (Algorithm 1, p. 6) driven by a Validation Engine using the official SysML v2 ANTLR lexer and parser plus basic scope checks such as identifier uniqueness (p. 7).

## Evaluation and metrics (figures with their page)
The benchmark comprises N = 20 hand-written prompts U1–U20 across multiple engineering domains, with about 15% involving constructs absent from the 92-example database (Table 2, p. 8). Five systems are evaluated: SysMLAgent, BL1 (plain GPT-4o-mini), BL2 (plain Gemini 2.5 Pro), Agent_NoRAG, and LLM_Raw+RAG (p. 8). Metrics are solved prompts (%), counting any returned output, valid or not (pp. 8–9), syntactic validity rate (%), and a 1–3 manual quality score assigned by one MBSE expert (Table 3, p. 9). In Table 4 and Fig. 3 (p. 10), SysMLAgent reaches 100% / 100% / 2.5 ± 0.3 (ten 2s, ten 3s); BL1 and BL2 reach 100% / 0% / 1 ± 0 (twenty 1s); Agent_NoRAG reaches 20% / 20% / 1 ± 0 (four 1s, because invalid outputs were dropped before quality scoring, p. 9); LLM_Raw+RAG reaches 100% / 55% / 1.9 ± 0.4 (nine 1s, four 2s, seven 3s). Two standard deviations in Table 4 contradict Fig. 3's counts: ten 2s and ten 3s give an exact population standard deviation of 0.50 (sample 0.51), not 0.3, while nine 1s, four 2s, and seven 3s give 0.89 (sample 0.91), not 0.4.

## Result
Only the full SysMLAgent achieves 100% syntactic validity (quality 2.5), whereas raw LLMs score 0%, retrieval alone reaches 55%, and validation without retrieval succeeds on only 20% because repair fails without a valid structural starting point (pp. 9–10).

## Limitation with respect to our problem (copilot grounded in a digital thread graph, compared with the same LLM without the graph)
"First, the system's performance heavily depends on the quality and diversity of the examples stored in the RAG database." (p. 11). OM1 retrieves flat description–code pairs from 92 isolated examples rather than traversing a digital thread graph, and targets model generation rather than engineering Q&A. ANTLR checks grammar and shallow scope rules but misses behavioral or physical semantics, leaving half of SysMLAgent's valid models at quality 2/3 (pp. 9–10). Furthermore, evaluation uses 20 prompts (without separate scores for the ~15% out-of-database cases), one rater without inter-annotator agreement, survivor-filtered scoring for Agent_NoRAG, zero SysML v2 examples for BL2, no exact latency data, and data only "on request" (pp. 9–11).

## What it gives us (reuse or difference)
We can reuse OM1's component-wise ablation structure (ungrounded LLM vs. +RAG vs. +Validator vs. full loop), deterministic parser verification loops (validating generated Cypher/SPARQL queries before execution), and the 1–3 semantic fidelity rubric (Table 3, p. 9). Unlike OM1, our copilot retrieves over a typed multi-relational graph and requires multiple evaluators and context parity across baselines.

## Questions from another member

Questions asked orally by Ferdinand Lacroix on 2026-11-29: 1. How does the agent combine example retrieval and validation, and why are both needed? (answered: yes). 2. What does "solved" really measure, and is the quality comparison between configurations fair? (answered: yes).
