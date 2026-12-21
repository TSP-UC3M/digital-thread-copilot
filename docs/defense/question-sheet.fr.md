# Questions attendues

Questions que le jury peut poser après la présentation. Pour chacune : la réponse à dire, écrite pour être prononcée en environ 20 secondes (40 à 50 mots, en anglais pour la soutenance), et la page qui contient la preuve si le jury en demande plus. Treize questions viennent de la banque de questions tenue pendant le projet ; les autres portent sur le résultat de l'évaluation et le travail ajouté avant le gel des fonctionnalités. Chaque chiffre est copié de la page nommée sous la réponse.

!!! note "À relire par l'équipe"
    Chaque membre lit les réponses de la partie qu'il ou elle présente, les corrige, et les dit à voix haute une fois avant la répétition.

## Problème et approche

### 1. Pourquoi ne pas coller tous les artefacts dans ChatGPT ?

C'est exactement notre configuration de référence R2 : le même modèle avec le fil entier dans son prompt. Nous l'avons mesurée. R2 atteint un rappel de 0,811 et une précision de 0,582 ; le copilote 0,900 et 0,768. Le copilote est plus haut sur les deux, mais la différence de rappel n'est pas significative.

Preuve : [Résultats de l'évaluation](../05-evaluation.md).

### 2. Pourquoi ce cas d'étude ?

La pompe à perfusion GPCA est publique et critique pour la sécurité. Elle vient avec des exigences, une architecture et du matériel de vérification, ce qui est rare en données ouvertes. Nous avons pu citer chaque source avec sa licence, et une pompe à perfusion est le type de dispositif où l'analyse d'impact compte vraiment.

Preuve : [Artefacts du cas d'étude](../case-study.md), `data/gpca/PROVENANCE.md`.

### 3. Comment avez-vous sélectionné l'état de l'art ?

Nous avons figé un protocole de recherche avant de lancer les requêtes, cherché dans deux bases de données, et trié 53 notices sur le titre et le résumé. Un deuxième membre a trié indépendamment 20 % tirés au hasard. Puis nous avons évalué les textes complets. Chaque écart au protocole est déclaré sur la page.

Preuve : [État de l'art](../01-state-of-the-art/index.md).

### 4. Quelles normes utilisez-vous ?

La notation textuelle SysML v2 pour le modèle, ReqIF pour les exigences, OWL 2 et SHACL pour l'ontologie et sa validation, SPARQL pour les requêtes, OSLC RM et QM pour l'alignement, JUnit XML pour les résultats de test, ISO 42010 pour la description de l'architecture et MADR pour nos enregistrements de décision.

Preuve : [Architecture](../02-architecture.md), [Ontologie](../04-ontology.md).

### 5. Pourquoi citer l'IEC 62304 ? Votre copilote est-il conforme ?

L'IEC 62304 est la norme internationale du cycle de vie du logiciel des dispositifs médicaux. Elle exige la traçabilité : chaque exigence reliée à sa conception, à ses tests et à leurs résultats, avec des preuves. Nous la citons pour justifier le besoin, pas comme une revendication : notre copilote est un prototype, non certifié.

Preuve : [Énoncé du problème](../00-planteamiento.md).

## Architecture et technologie

### 6. Comment empêchez-vous les artefacts hallucinés ?

Deux barrières. D'abord, le modèle ne voit jamais le graphe directement : il peut seulement appeler des outils déterministes. Ensuite, un garde-fou vérifie chaque identifiant de la réponse ; si un identifiant ne vient pas d'un résultat d'outil de cette réponse, il est rejeté. Dans l'évaluation, le copilote n'a cité aucun identifiant qui n'existe pas.

Preuve : [ADR-0016](../adr/0016-guardrail-against-ungrounded-identifiers.md), [Résultats de l'évaluation](../05-evaluation.md).

### 7. Le cours dit que RDF n'est pas pour les développeurs. Pourquoi RDF ?

Les développeurs n'écrivent jamais de RDF ici. Les adaptateurs d'ingestion le produisent à partir des fichiers habituels, et le copilote ne l'atteint que par des outils. Ce que RDF nous apporte : la validation SHACL, qui joue le rôle des resource shapes d'OSLC, les requêtes SPARQL, et le vocabulaire OSLC pour l'alignement avec d'autres outils.

Preuve : [ADR-0003](../adr/0003-graph-store-rdflib.md), [ADR-0018](../adr/0018-ontology-vocabulary-oslc-mapping.md).

### 8. Quel est le lien entre votre travail et l'API SysML v2 ?

Nous analysons la notation textuelle SysML v2 directement depuis les fichiers. L'API SysML v2 serait simplement un autre adaptateur d'entrée dans notre architecture : le graphe et les outils ne changeraient pas. Nous ne l'avons pas construite, parce que les fichiers suffisaient pour le cas d'étude.

Preuve : [ADR-0004](../adr/0004-sysml-v2-parsing.md).

### 9. Pourquoi ne pas exposer les outils comme un serveur MCP ?

C'est possible et peu coûteux. Les outils sont un port de notre architecture hexagonale, donc un serveur MCP serait un adaptateur de plus devant les mêmes outils. Nous l'avons laissé hors périmètre pour finir d'abord l'évaluation ; c'est une suite naturelle.

Preuve : [ADR-0017](../adr/0017-architectural-style-and-design-patterns.md), [ADR-0002](../adr/0002-agent-stack-github-copilot-sdk.md).

### 10. Comment un évaluateur peut-il le lancer ?

Avec une seule commande : Docker Compose construit, teste et démarre le chat web. Aucun compte ni clé n'est nécessaire, car un mode rejeu répond à partir d'appels au modèle enregistrés. Avec une clé, le même système tourne avec un modèle en direct.

Preuve : [Guide d'exploitation](../operations.md), [ADR-0010](../adr/0010-llm-access-and-replay-mode.md), [ADR-0011](../adr/0011-packaging-docker-compose.md).

### 11. Et la proposition d'architecture à partir des exigences, demandée par l'énoncé ?

Elle est construite. La commande `/architecture` lit les exigences avec les outils, propose des parties qui les satisfont, et écrit un extrait SysML v2 qui doit se parser avec zéro erreur avant d'être montré ; rien n'est écrit tant que l'ingénieur ne confirme pas. Limites : structurelle seulement, parties et liens satisfy, et notre modèle local de 8B n'a pas pu la produire.

Preuve : [Guide utilisateur](../user-guide.md) ; étape H5 du plan ; décisions H5-T, H5-REC et T1-FG ; `src/digital_thread_copilot/core/tools/propose_architecture.py`.

### 12. Pourquoi le cœur importe-t-il sysmlpy ?

L'outil de proposition vérifie son extrait avec le parseur SysML v2, donc le cœur l'utilise comme une bibliothèque d'analyse, comme rdflib pour le graphe. Notre règle de dépendance interdit seulement au cœur d'importer les autres parties du projet, et import-linter vérifie cette règle en intégration continue.

Preuve : [ADR-0017](../adr/0017-architectural-style-and-design-patterns.md) ; `pyproject.toml`, section `tool.importlinter`.

### 13. Pourquoi le modèle ne lit-il jamais le graphe, et appelle seulement des outils ? Était-ce imposé ?

Notre choix et notre hypothèse ; l'énoncé demande des réponses ancrées et des actions par des outils. Par des outils, le modèle ne peut pas inventer un artefact, les requêtes sont exactes et répétables, et le fil n'a pas besoin de tenir dans le prompt. Le prix : le modèle doit choisir le bon outil, et cet outil doit exister.

Preuve : [Énoncé du problème](../00-planteamiento.md), [Architecture](../02-architecture.md), [ADR-0016](../adr/0016-guardrail-against-ungrounded-identifiers.md).

### 14. Qu'appelez-vous un copilote ?

Un assistant qui travaille à côté de l'ingénieur, comme le copilote d'un avion : il répond, propose et agit à la demande, mais l'ingénieur décide. Le nôtre répond depuis le graphe par des outils, cite les identifiants de ses sources, et n'écrit rien sans confirmation.

Preuve : [Énoncé du problème](../00-planteamiento.md).

## Évaluation

### 15. Votre hypothèse est rejetée. Est-ce un échec ?

Non, c'est un résultat. La précision est de 0,768 pour un seuil de 0,90, et le rappel n'est pas significativement plus haut que celui de R2. Nous avons fixé les seuils et la règle de décision avant toute exécution, donc nous rapportons le rejet tel quel, avec chaque seuil et les menaces à la validité.

Preuve : [Résultats de l'évaluation](../05-evaluation.md).

### 16. Alors, qu'apporte le copilote ?

L'ancrage et la rapidité. Aucun des identifiants qu'il cite n'est inventé, contre 81,2 % inventés pour le même modèle avec la question seule, et 1,0 % avec le fil entier dans le prompt. Il répond aussi en 26 secondes contre 67 pour R2, en médiane par question.

Preuve : [Résultats de l'évaluation](../05-evaluation.md), Discussion.

### 17. Pourquoi la différence avec R2 n'est-elle pas significative ?

Vingt questions donnent une faible puissance statistique, et sur 12 des 20 questions les deux configurations atteignent exactement le même rappel, donc le test les écarte. Le résultat est non concluant : ce n'est pas une preuve qu'il n'y a pas de différence.

Preuve : [Résultats de l'évaluation](../05-evaluation.md), Paired test.

### 18. R2 fonctionnerait-il encore sur un vrai projet ?

Sur notre cas d'étude, le fil entier utilise 30,7 % du contexte du modèle. Par projection, non mesurée, il cesserait de tenir à environ 3,3 fois le cas d'étude, soit environ 39 exigences. Le copilote envoie au plus 1 176 tokens par appel, quelle que soit la taille du fil.

Preuve : [Résultats de l'évaluation](../05-evaluation.md), Size of the prompts.

### 19. La réplication donne de meilleurs chiffres. Pourquoi ne pas l'utiliser ?

Parce que ce n'est pas la configuration à laquelle nous nous étions engagés. Le fournisseur a choisi le modèle à chaque appel, il n'était pas figé, et les réglages différaient. Nous avions décidé avant les exécutions qu'une réplication est rapportée à part et ne décide jamais de l'hypothèse, donc nous avons gardé cette règle.

Preuve : [Résultats de l'évaluation](../05-evaluation.md), Replication ; [ADR-0015](../adr/0015-evaluation-model.md).

### 20. Vous avez écrit vous-mêmes les questions et les réponses. Est-ce équitable ?

C'est une menace à la validité, et nous la nommons. Pour la limiter, les questions ont été figées par un tag avant toute exécution, relues par un membre qui ne les avait pas écrites, et les réponses de référence sont dérivées par un script à partir des liens de référence, pas écrites à la main.

Preuve : [Résultats de l'évaluation](../05-evaluation.md), Threats to validity.

### 21. Quelle est la différence entre vérification et validation dans votre projet ?

Vérification : chaque exigence a des tests qui tournent en intégration continue, et la matrice de traçabilité montre le résultat. Validation : nous testons si le système remplit son but, avec l'hypothèse sur les questions de référence et le scénario de bout en bout que vous avez vu dans la démonstration.

Preuve : [Traçabilité](../traceability.md), [Protocole d'évaluation](../evaluation-protocol.md), [Script de démonstration](demo-script.md).

### 22. Pourquoi le copilote échoue-t-il sur Q16 et Q20 ?

Les deux questions demandent de compter les tests de chaque exigence : plus d'un, exactement un. Aucun de nos outils ne compte. Le copilote a appelé l'outil des trous de couverture, qui liste les exigences sans test, puis a dit qu'il n'avait aucun artefact à l'appui, ou a mal utilisé ces identifiants. R2, avec le texte entier, pouvait compter.

Preuve : `eval/runs/measurement.json` (réponses et appels d'outils de Q16 et Q20, configuration C) ; [Résultats de l'évaluation](../05-evaluation.md).

### 23. Pourquoi n'a-t-il pas appelé trace sur chaque exigence ?

Dans les 60 exécutions du copilote, le modèle a fait exactement un appel d'outil. Notre instruction lui demande d'appeler un outil avant de répondre, pas de planifier plusieurs appels, et le modèle de 8 milliards de paramètres tournait avec le raisonnement désactivé. Un outil de comptage, puis un agent autorisé à planifier plusieurs appels, sont nos premières améliorations.

Preuve : `eval/runs/measurement.json` ; message système dans `src/digital_thread_copilot/copilot/agent.py` ; [Améliorations après la soutenance](../process/v2-after-defense.md).

### 24. Le garde-fou arrête-t-il les mauvaises réponses ?

Non : il arrête les identifiants inventés, pas les vrais mal utilisés. Dans Q20, le copilote a cité GPCA-R10 et GPCA-R12 comme vérifiées par exactement un test ; les deux existent, mais aucun test ne les vérifiait dans le cas d'étude. Le garde-fou les a laissées passer, ce qui est une des raisons pour lesquelles la précision est de 0,768.

Preuve : [ADR-0016](../adr/0016-guardrail-against-ungrounded-identifiers.md) ; `eval/runs/measurement.json`.

### 25. Alors R2 est aussi bon que le copilote ?

Sur ce petit cas, presque : C est meilleur sur chaque moyenne, mais aucune différence n'est significative avec 20 questions, et avec un autre modèle ils sont à égalité. La différence, c'est l'échelle : R2 envoie le fil entier, 30 % du contexte ; C moins de 5 %, ce qui ne devrait pas croître avec le fil.

Preuve : [Résultats de l'évaluation](../05-evaluation.md), sections « Secondary comparisons », « Size of the prompts and scaling » et « Replication ».

### 26. Pourquoi le raisonnement a-t-il été désactivé ? N'aurait-il pas aidé ?

Nous l'avons décidé après le spike du 2026-11-16 : avec le raisonnement activé, le modèle sautait un appel d'outil sur trois. Et les 180 exécutions prenaient déjà environ une nuit sur un ordinateur. Que le raisonnement l'aide à planifier plusieurs appels n'a pas été mesuré : c'est une amélioration légitime à tester.

Preuve : [ADR-0015](../adr/0015-evaluation-model.md), décision du 2026-11-16 ; [Protocole d'évaluation](../evaluation-protocol.md), section 3.

## Processus et équipe

### 27. Comment avez-vous utilisé l'IA générative ?

À deux endroits. Dans le processus, pour des brouillons, des relectures, de l'aide au tri et des propositions de code ; chaque usage est listé avec la façon dont un membre l'a vérifié. Dans le système, comme modèle du copilote. Les décisions et les approbations sont restées aux membres.

Preuve : [Usage de l'IA](../ai-usage.md).

### 28. Qui a fait quoi ?

Chaque bloc du plan a un responsable et un relecteur, et chaque pull request montre son auteur et une approbation par un autre membre avec une note. En bref : le copilote et l'état de l'art pour Ferdinand, les données, l'ontologie et l'évaluation pour Elio, le processus, la CI et les garde-fous pour Séléné.

Preuve : [Équipe](../team.md), [Backlog produit](../process/backlog.md).

### 29. Comment avez-vous appliqué Scrum ?

Quatre sprints d'une semaine. Chaque étape du plan est une issue GitHub avec une étiquette de sprint et un milestone ; chaque sprint a une revue et une rétrospective. Chaque changement passe par une pull request relue par un autre membre, et le backlog est exporté dans le dépôt.

Preuve : [Processus](../process/index.md), [Backlog produit](../process/backlog.md).
