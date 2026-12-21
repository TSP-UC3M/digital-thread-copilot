---
status: v2
---

# Questions attendues de la version 2

Questions probables sur la version 2, avec la réponse à dire en environ 20 secondes et la preuve derrière, dans le
style des [questions attendues](question-sheet.md) de la soutenance. Chaque chiffre est copié d'un fichier de runs
de `eval/runs/` ou de la page nommée sous la réponse ; le tour 2 n'a pas encore de page de résultats, donc ses
chiffres viennent de ses fichiers de runs (`v2r2-measurement.json`, `v2r2-heldout.json`, pull request #207) et de
la [présentation de la version 2](v2-presentation.md).

## La version 2 en bref

### 1. Qu'est-ce que la version 2, en une phrase ?

Le même copilote, amélioré après la soutenance sur les questions où la version 1 échouait, et mesuré de nouveau
avec le protocole de la version 1. Sur les 20 questions gelées, il atteint maintenant les 4 seuils ; sur 10
nouvelles questions held-out, 2 sur 4 ; sur un cas d'étude cinq fois plus grand, 4 sur 4.

Preuve : [Présentation de la version 2](v2-presentation.md).

### 2. Que sont le tour 1 et le tour 2 ?

Deux campagnes de mesure avec le même protocole. Tour 1 (2026-12-17, 300 runs, #180) : de meilleures descriptions
d'outils, l'outil `coverage_matrix`, des exemples résolus, un filtre sur l'outil `impact`. Tour 2 (2026-12-18,
270 runs, #207) : en plus, un agent unique qui choisit ses outils et deux outils de lecture. Le tour 1 a monté la
précision ; le tour 2 a atteint les seuils. Le cas d'étude agrandi (scénario B) est une troisième mesure, à part (B6).

Preuve : [Résultats de la version 2](../evaluation/v2-results.md) (tour 1) ; `eval/runs/v2r2-measurement.json` (tour 2).

### 3. Qu'est-ce qui a changé dans l'agent ?

Des descriptions d'outils qui disent quand appeler un outil plusieurs fois, un outil qui compte les tests de
chaque exigence, trois exemples résolus dans le message système, puis un agent unique qui répond, rédige un test
ou propose une architecture de lui-même. Le modèle, le garde-fou, les métriques et les seuils n'ont pas changé.

Preuve : [Résultats de la version 2](../evaluation/v2-results.md), section « What changed in the agent ».

## Résultats

### 4. Alors l'hypothèse est vérifiée maintenant ?

Sur les questions gelées, oui : rappel 1,000, précision 0,976, aucun identifiant inventé, et meilleur que R2 avec
p = 0,0156. Mais nous connaissions ces questions pendant l'amélioration de l'agent. Sur les questions held-out,
jamais vues, elle reste rejetée. Sur le cas d'étude agrandi, elle est acceptée. Donc : vérifiée, sauf sur des
questions jamais vues.

Preuve : `eval/runs/v2r2-measurement.json`, `eval/runs/v2r2-heldout.json` ; [Résultats sur le cas d'étude agrandi](../evaluation/v2-scale-results.md).

### 5. Pourquoi le rappel sur les questions held-out est-il sous 0,90 ?

Il est de 0,833. Sept des dix questions sont parfaites. H09 échoue sur ses 3 runs : l'agent trouve les bonnes
exigences avec `trace`, puis interroge `coverage_matrix` sur R01 à R03, les identifiants des exemples résolus, au
lieu de celles qu'il vient de trouver. H09 seule coûte 0,10 de rappel. Les questions en chaîne restent le point
faible.

Preuve : `eval/runs/v2r2-heldout.json` (runs de H09, configuration C).

### 6. Pourquoi le gain sur R2 n'est-il pas significatif sur les questions held-out ?

Dix questions donnent très peu de puissance à un test apparié : le rappel de C dépasse celui de R2 de 0,318, mais
p = 0,0742. C'est non concluant, pas une preuve d'absence de différence. Un jeu held-out plus grand, gelé avant
tout run, est la première étape de la version suivante.

Preuve : `eval/runs/v2r2-heldout.json` ; [Protocole d'évaluation](../evaluation-protocol.md), section 5.

### 7. Que montre le cas d'étude agrandi ?

Le fil passe à 60 exigences, environ 1,2 fois le contexte du modèle, donc R2 n'en reçoit que 62,1 %. Le copilote
garde un rappel de 0,907 et une précision de 0,927 ; R2 tombe à 0,476. Le gain est de +0,432, p = 0,0005 : au-delà
de la taille du prompt, le graphe fait la différence.

Preuve : [Résultats sur le cas d'étude agrandi](../evaluation/v2-scale-results.md).

### 8. Est-il juste de couper le fil donné à R2 ?

C'est la situation que nous voulions tester : sur un vrai projet, le fil ne tient pas dans le prompt. Le harnais
coupe le texte à la taille du contexte et enregistre la part envoyée. Sur le petit cas d'étude, où le fil entier
tient, R2 atteint un rappel de 0,837 contre 1,000 pour le copilote au tour 2.

Preuve : [Résultats sur le cas d'étude agrandi](../evaluation/v2-scale-results.md) ; `eval/runs/v2r2-measurement.json`.

### 9. Le copilote n'invente-t-il toujours rien ?

Oui : 0,0 % d'identifiants inventés à chaque tour et sur chaque jeu de questions. Le même modèle sans ses outils
invente 74 à 83 % de ce qu'il cite sur les questions gelées. Le prix, c'est le temps : 47,7 secondes par question
contre 30,1 en version 1, parce que l'agent fait maintenant plusieurs appels.

Preuve : `eval/runs/measurement.json`, `v2-measurement.json`, `v2r2-measurement.json`.

### 10. Le tour 2 est-il meilleur que le tour 1 ?

Sur les seuils, oui : le tour 1 est rejeté, le tour 2 accepté sur les questions gelées. Question par question, la
différence n'est pas significative, p = 0,25 sur les deux jeux. Ce test n'était pas dans le protocole, donc nous
le présentons comme exploratoire.

Preuve : pull request #207 ; [Présentation de la version 2](v2-presentation.md).

## Méthode et validité

### 11. Avez-vous réglé l'agent sur les questions de test ?

Sur les gelées, en partie : Q16 et Q20 nous ont menés à l'outil de comptage, donc le résultat gelé peut être
optimiste. C'est pourquoi nous avons écrit 10 questions held-out, gelées par leur SHA-256 avant tout run de la
version 2 et jamais utilisées pour régler l'agent. C'est le test le plus juste, et nous le présentons en premier.

Preuve : `eval/questions-heldout.yaml` ; [Résultats de la version 2](../evaluation/v2-results.md), section « 10 held-out questions ».

### 12. Qui a écrit les nouvelles questions ?

Un assistant d'IA, à partir des seuls liens de référence, avant tout run sur elles ; les réponses de référence
sont dérivées par un script, pas à la main. Ferdinand Lacroix a relu les questions held-out et du cas agrandi
après les runs ; la relecture est notée à part pour que les fichiers gelés gardent leur hash. Les questions du
véhicule ne sont pas encore relues.

Preuve : `eval/question-reviews.yaml` ; [Protocole du cas d'étude agrandi](../evaluation/v2-scale-protocol.md).

### 13. Que voulez-vous dire par « l'agent à 9 outils » ?

L'agent mesuré a 9 outils, les outils de lecture de l'évaluation. L'agent du chat web en a 11 : il ajoute la
rédaction d'un cas de test et la proposition d'architecture, dont les questions d'évaluation n'ont pas besoin. Donc
l'agent du chat n'est pas mesuré, et nous le disons.

Preuve : `src/digital_thread_copilot/core/tools/__init__.py` ; pull request #207.

### 14. Et le second cas d'étude ?

Le Simple Vehicle Model de SysML v2 : 7 exigences, 5 cas de test et 8 questions. Le copilote tourne dessus sans
changement de code, ce qui montre qu'il n'est pas lié à la pompe. Il est testé en intégration continue, pas mesuré.

Preuve : `data/svm` ; pull request #208.

## Technologie

### 15. Pourquoi ne pas forcer le modèle à appeler un outil ?

Nous l'avons vérifié dans un spike : le GitHub Copilot SDK n'a pas de réglage `tool_choice`, son moteur n'envoie
pas le champ, et Ollama l'ignore de toute façon. Nous avons donc guidé le modèle autrement : descriptions
d'outils, outil de comptage et exemples résolus dans le message système.

Preuve : [Spike : forcer un appel d'outil](../process/v2-tool-choice-spike.md).

### 16. Pourquoi seulement qwen3:8b sur Ollama, et pas un modèle GitHub Copilot ?

Tout passe par le GitHub Copilot SDK, avec Ollama comme fournisseur. Un modèle local est gratuit, figé par son
digest, et n'importe qui peut refaire les runs sans compte. Avec un plan Copilot gratuit, le SDK n'offre que
`auto`, choisi par Copilot et non figé. Un modèle Copilot peut servir de réplication, rapportée à part.

Preuve : [ADR-0015](../adr/0015-evaluation-model.md).

### 17. Que feriez-vous ensuite ?

Un jeu held-out plus grand, gelé avant tout run, pour un test assez puissant ; la relecture des questions du
véhicule ; une réplication avec un autre modèle ; et le raisonnement activé, que nous n'avons jamais mesuré.

Preuve : [Présentation de la version 2](v2-presentation.md) ; [Résultats de la version 2](../evaluation/v2-results.md), section « Not measured ».
