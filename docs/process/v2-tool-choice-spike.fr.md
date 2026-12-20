---
status: v2
---

# Spike : forcer un appel d'outil avec `tool_choice`

Étape A0 du plan de la version 2 (scénario A, qualité de l'agent sur les questions agrégées), 2026-12-16. Question : le
copilote peut-il forcer le modèle à appeler un outil, avec `tool_choice` réglé sur `required` (ou un équivalent), via le
GitHub Copilot SDK 1.0.34 épinglé dans `requirements-dev.txt`, avec qwen3:8b sur Ollama et avec GitHub Copilot
`auto` ? Si oui, l'étape A3 le branche dans `src/digital_thread_copilot/llm/live.py`.

## Réponse

Non, pas via le SDK. Le SDK n'a aucun réglage pour cela, son runtime n'envoie pas le champ, et Ollama ne
le lit pas. L'étape A3 ne branche pas `tool_choice` dans `llm/live.py` ; le scénario A s'appuie sur les descriptions des outils
(A1), l'outil de matrice de couverture (A2) et des exemples résolus dans le message système (A3).

## Preuves

| Question | Constat | Comment cela a été vérifié |
| --- | --- | --- |
| Le SDK expose-t-il `tool_choice` ? | Non. `CopilotClient.create_session` prend 101 arguments nommés, aucun n'est `tool_choice`, et pas de `**kwargs` ; `send` et `send_and_wait` n'en prennent pas non plus. Le code source du paquet ne contient aucune occurrence de `tool_choice` ou `toolChoice`. Le réglage le plus proche est `allow_multiple_tool_calls`, que le SDK décrit comme « a provider hint, not an execution guarantee ». | `inspect.signature` sur le paquet installé (`github-copilot-sdk` 1.0.34), et une recherche dans son code source |
| Le runtime du SDK envoie-t-il `tool_choice` au fournisseur ? | Non. Via un proxy d'enregistrement, une session par API, construite comme dans `llm/live.py` (notre outil seulement, message système remplacé) : la requête vers `/v1/chat/completions` portait les champs `messages`, `model`, `tools` ; la requête vers `/v1/responses` portait `input`, `instructions`, `model`, `parallel_tool_calls`, `prompt_cache_key`, `reasoning`, `store`, `tools`. Pas de `tool_choice` dans l'une ni dans l'autre. | Script du spike, runtime Copilot CLI 1.0.112 (la version que télécharge le SDK 1.0.34), devant un bouchon local de l'API compatible OpenAI sous Linux, 2026-12-16 |
| Ollama lit-il `tool_choice` ? | Non, sur les deux API. Sa documentation indique `tool_choice` comme non pris en charge sur `/v1/chat/completions`. Dans le code source d'Ollama 0.40.18 (la version de l'évaluation), les structures de requête de `/v1/chat/completions` et `/v1/responses` n'ont pas de champ `tool_choice`, donc le champ est abandonné au décodage du JSON, et chaque réponse de `/v1/responses` indique `"tool_choice": "auto"` quoi qu'on ait demandé. | [Compatibilité OpenAI d'Ollama, v0.40.18](https://github.com/ollama/ollama/blob/v0.40.18/docs/api/openai-compatibility.mdx), [`openai/openai.go`](https://github.com/ollama/ollama/blob/v0.40.18/openai/openai.go) et [`openai/responses.go`](https://github.com/ollama/ollama/blob/v0.40.18/openai/responses.go) au tag v0.40.18 |
| Que fait qwen3:8b avec `tool_choice: "required"` envoyé directement à Ollama ? | Il n'appelle pas l'outil. Sur un prompt qui n'a besoin d'aucun outil (« Reply with the single word: hello. »), avec un outil proposé, l'outil a été appelé dans 0 exécution sur 3 pour chaque valeur de `tool_choice` (absent, `required`, `none`), sur les deux API : le même comportement quoi qu'on ait demandé, comme attendu quand le champ est abandonné. Chaque exécution a répondu « hello ». | Script du spike, partie « Ollama appelé directement », Ollama 0.40.21 avec qwen3:8b sur l'ordinateur qui sert l'évaluation (Windows 11), 2026-12-16 ; la même exécution a confirmé via le proxy d'enregistrement que le runtime du SDK n'envoie pas `tool_choice` sur les deux API |
| GitHub Copilot `auto` | Même SDK, donc aucun moyen de le demander depuis le copilote. Que le runtime envoie `tool_choice` à GitHub dans ses propres requêtes n'est pas mesuré : le runtime est un binaire fermé et son trafic vers GitHub est chiffré. | |

## Conséquence pour l'étape A3

- `llm/live.py` reste tel quel : il n'y a aucun argument à passer. Contourner le SDK (appeler Ollama directement)
  n'aiderait pas non plus, puisque Ollama abandonne le champ, et cela sortirait de l'architecture de l'ADR-0002.
- Un premier appel forcé ne corrigerait de toute façon pas les échecs de la v1.0.0 : l'agent a fait un appel d'outil dans chacune des
  60 exécutions de la configuration C ([améliorations après la soutenance](v2-after-defense.md)), et sur Q16 et Q20 cet
  appel a été fait mais n'a pas suffi ([résultats par question](../evaluation/per-question.md)) ; `required` force
  au moins un appel, pas plusieurs.
- Les leviers gardés pour le scénario A sont ceux du plan : des descriptions qui disent quand appeler un outil plusieurs
  fois (A1), un outil qui renvoie toute la matrice de couverture en un seul appel (A2), et des exemples résolus dans le
  message système (A3).
