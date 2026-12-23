# Architecture

!!! v3-legend "À lire d'abord : ce qui existe aujourd'hui"
    Cette page a été écrite en novembre 2026, avant la plus grande partie du code, et son texte est conservé. Depuis :

    - tous les composants ci-dessous ont été construits, **sauf `export`** : les exigences ne sont pas exportées en ReqIF 1.2, et le fichier `requirements.reqif` n'existe pas ;
    - les trois extensions annoncées « seulement si le temps le permet » ont été construites : réingestion à chaque modification, extraits SysML v2 et rapports de traçabilité, dessin du sous-graphe interrogé ;
    - la pompe a un modèle de référence exécutable, et l'outil `test_results` y exécute les cas de test ;
    - l'agent a huit outils de lecture (`search`, `trace`, `impact`, `test_results`, `coverage_gaps`, `coverage_matrix`, `list_artifacts`, `query_graph`). Trois autres rédigent un brouillon ou un rapport, et `change_review` répond à la commande `/review` ;
    - l'[ADR-0015](adr/0015-evaluation-model.md), marqué comme proposé ci-dessous, est accepté.

    Le code tel qu'il est maintenant est décrit dans la [référence](reference/index.md).

!!! note "Statut"
    Objectifs validés par le professeur en cours le 2026-11-19, avec la demande de nommer l'architecture, les patrons de conception, l'ontologie et le format de chaque artefact : cette page y répond. Aucun composant décrit ici n'est encore implémenté, sauf le squelette des paquets. Les identifiants d'exigences sont ceux du brouillon des exigences du projet (étape C1).

Le système répond aux questions de traçabilité, d'impact et de couverture d'un ingénieur en laissant un modèle de langage appeler des outils déterministes sur un graphe des artefacts du projet. Le modèle ne lit jamais directement les artefacts : il choisit des outils, et chaque identifiant d'une réponse doit venir d'un résultat d'outil.

## Base de la description

La description suit les termes de l'ISO/IEC/IEEE 42010:2022 (parties prenantes, leurs préoccupations, et une vue par groupe de préoccupations). Les diagrammes suivent les niveaux du modèle C4 : contexte du système, conteneurs, composants, plus une vue dynamique.

| Partie prenante | Préoccupation | Vue |
| --- | --- | --- |
| Ingénieur | Quels artefacts répondent à ma question, et puis-je leur faire confiance ? | 1 Contexte, 4 Dynamique |
| Évaluateur, équipe enseignante | Puis-je le construire, le tester et le lancer avec une seule commande, avec ou sans clé de modèle ? | 2 Conteneurs |
| Équipe de développement | Où vit chaque responsabilité, et qu'est-ce qui peut dépendre de quoi ? | 3 Composants |
| Jury de la soutenance | L'affirmation de traçabilité est-elle visible et vérifiable ? | 4 Dynamique, matrice de vérification |

## Style et patrons de conception

Architecture hexagonale (ports et adaptateurs) : le graphe et les outils sont le cœur ; les formats, le fournisseur de modèle et l'interface sont des adaptateurs en bordure. Décision, options et références : [ADR-0017](adr/0017-architectural-style-and-design-patterns.md).

| Patron | Où il s'applique | Paquet |
| --- | --- | --- |
| Hexagonal (ports et adaptateurs) | Tout le système ; le cœur définit les ports | tous |
| Pipes and Filters | Ingestion : lire, convertir en RDF, valider avec SHACL, charger | `ingest` |
| Adapter | Un adaptateur par format en entrée, ReqIF 1.2 en sortie | `ingest`, `export` |
| Repository | Les outils lisent le graphe à travers un seul objet qui exécute les requêtes SPARQL | `core` |
| ReAct | Boucle de l'agent sur le GitHub Copilot SDK : raisonner, appeler un outil, lire, répondre | `copilot` |
| Chain of Responsibility | Validateurs d'une réponse avant son affichage | `copilot` |
| Command | Actions d'écriture : confirmées par l'ingénieur, puis exécutées et journalisées | `copilot` |
| Strategy | Fournisseur de modèle par configuration : réel ou rejeu | `llm` |

Règle de dépendance, imposée en CI par un contrat import-linter dès le premier code du bloc G : `core` n'importe rien du projet ; `ingest`, `export` et `copilot` importent `core` ; `llm` et `ui` importent `copilot`.

## Vue 1 : contexte du système (C4 niveau 1)

```mermaid
flowchart LR
    engineer([Ingénieur])
    evaluator([Évaluateur])
    system[digital-thread-copilot<br/>répond aux questions sur le fil numérique<br/>avec les identifiants des artefacts cités]
    repo[(Dépôt d'ingénierie :<br/>exigences, modèle SysML v2,<br/>cas de test, ontologie)]
    llm[[Fournisseur de LLM<br/>choisi par configuration]]
    engineer -- question, confirmations --> system
    system -- réponse avec identifiants --> engineer
    system -- lit les artefacts, écrit les brouillons confirmés --> repo
    system -- prompts et résultats d'outils --> llm
    evaluator -- une commande : construire, tester, lancer --> system
```

Le dépôt d'ingénierie est la source de vérité. Le fournisseur de LLM est en dehors du système et choisi par les paramètres d'environnement ([ADR-0010](adr/0010-llm-access-and-replay-mode.md)) ; sans identifiant, le fournisseur de rejeu sert des réponses enregistrées pour les tests et la démonstration.

## Vue 2 : conteneurs (C4 niveau 2)

```mermaid
flowchart TB
    engineer([Ingénieur, navigateur web])
    subgraph compose [Service Docker Compose : copilot]
        app[Application copilote<br/>Python 3.12, serveur Chainlit<br/>paquets ui, copilot, llm, core, ingest, export]
        rdf[(Graphe RDF<br/>rdflib, en mémoire)]
    end
    files[(Fichiers du dépôt<br/>YAML, SysML v2, Turtle)]
    llm[[Fournisseur de LLM<br/>modèle réel ou fichiers de rejeu]]
    ci[GitHub Actions<br/>lint, tests, matrice de vérification,<br/>documentation]
    engineer -- HTTP, chat web --> app
    app -- construit au démarrage --> rdf
    app <-- lit au démarrage, écrit les brouillons confirmés --> files
    app -- HTTPS ou rejeu --> llm
    ci -- lance les tests et le rejeu --> app
```

| Conteneur | Technologie | Registres de décision |
| --- | --- | --- |
| Application copilote | Python 3.12, Chainlit (version figée), un seul processus | [ADR-0007](adr/0007-user-interface-chat-framework.md), [ADR-0011](adr/0011-packaging-docker-compose.md) |
| Graphe RDF | rdflib, en mémoire, reconstruit à partir des fichiers au démarrage | [ADR-0003](adr/0003-graph-store-rdflib.md) |
| Fichiers du dépôt | YAML, notation textuelle SysML v2, Turtle | [ADR-0004](adr/0004-sysml-v2-parsing.md), [ADR-0005](adr/0005-requirements-format.md) |
| Fournisseur de LLM | Modèle réel via le GitHub Copilot SDK, ou réponses enregistrées | [ADR-0002](adr/0002-agent-stack-github-copilot-sdk.md), [ADR-0010](adr/0010-llm-access-and-replay-mode.md) |
| Intégration continue | GitHub Actions | [ADR-0013](adr/0013-code-quality-tools.md) |

## Vue 3 : composants (C4 niveau 3)

```mermaid
flowchart LR
    subgraph adapters_in [Adaptateurs pilotes]
        ui[ui<br/>gestionnaires Chainlit]
    end
    subgraph app [Application]
        agent[copilot.agent<br/>boucle ReAct, Copilot SDK]
        guard[copilot.guardrail<br/>chaîne de validateurs]
        commands[copilot.commands<br/>écritures confirmées et journalisées]
    end
    subgraph core [Cœur]
        tools[core.tools<br/>recherche, trace, impact,<br/>trous de couverture, exécution des tests,<br/>brouillon de cas de test]
        repo_obj[core.graph<br/>repository, SPARQL]
    end
    subgraph adapters_out [Adaptateurs pilotés]
        ingest[ingest<br/>lire, convertir, valider, charger]
        export[export<br/>ReqIF 1.2]
        llm[llm<br/>fournisseur réel ou de rejeu]
    end
    ui --> agent
    agent --> tools
    agent --> guard
    agent --> commands
    agent --> llm
    commands --> tools
    tools --> repo_obj
    ingest --> repo_obj
    export --> repo_obj
```

Depuis la version 2, l'agent a six outils par défaut : les cinq outils de l'étape H1 (recherche, trace, impact, résultats de test, trous de couverture) et `coverage_matrix` (étapes A2 et A3 du plan). Les outils de génération (`draft_test_case`, `traceability_report`, `propose_architecture`) et l'outil de revue de modification `change_review` (étape X4 du plan) ne sont ajoutés que par leur propre profil d'agent.
{ .v2 }

| Composant | Responsabilité | Patron | Registres de décision | Étapes du plan |
| --- | --- | --- | --- | --- |
| `ingest` | Lit chaque format d'artefact et charge les nœuds et les liens dans le graphe ; échoue sur une entrée mal formée ou une violation SHACL | Pipes and Filters, Adapter | [ADR-0004](adr/0004-sysml-v2-parsing.md), [ADR-0005](adr/0005-requirements-format.md) | G1 à G3 |
| `core.graph` | Contient le fil numérique ; le seul code qui exécute du SPARQL | Repository | [ADR-0003](adr/0003-graph-store-rdflib.md) | E1, E2 |
| `core.tools` | Fonctions déterministes avec un JSON Schema déclaré ; le seul moyen pour l'agent de lire ou d'agir | | [ADR-0002](adr/0002-agent-stack-github-copilot-sdk.md) | H1, H4 |
| `copilot.agent` | Envoie la question au modèle avec les schémas des outils, exécute les appels d'outils, renvoie un brouillon de réponse | ReAct | [ADR-0002](adr/0002-agent-stack-github-copilot-sdk.md) | H2, H6 |
| `copilot.guardrail` | Bloque une réponse dont les identifiants ne sont pas dans les résultats d'outils du tour | Chain of Responsibility | [ADR-0016](adr/0016-guardrail-against-ungrounded-identifiers.md) | H3 |
| `copilot.commands` | Montre chaque écriture à l'ingénieur, l'exécute après confirmation, la journalise | Command | [ADR-0017](adr/0017-architectural-style-and-design-patterns.md) | H3, H4 |
| `llm` | Fournisseur réel ou rejeu de réponses enregistrées, choisi par les paramètres d'environnement | Strategy | [ADR-0010](adr/0010-llm-access-and-replay-mode.md) | H7 |
| `ui` | Chat : question en entrée, étapes de l'agent et réponse fondée en sortie ; aucune logique | Adapter | [ADR-0007](adr/0007-user-interface-chat-framework.md) | H8 |
| `export` | Écrit les exigences en ReqIF 1.2 | Adapter | [ADR-0005](adr/0005-requirements-format.md) | D2 |
| Banc d'évaluation (`eval/`) | Exécute les questions de référence dans les trois configurations et calcule les métriques | | [ADR-0008](adr/0008-manual-baseline-design.md), [ADR-0015](adr/0015-evaluation-model.md) (proposé) | I1, I2 |

## Vue 4 : vue dynamique d'une requête

Question tirée de l'énoncé du projet : « quels tests sont affectés par cette modification ? »

```mermaid
sequenceDiagram
    actor E as Ingénieur
    participant UI as ui (Chainlit)
    participant A as copilot.agent
    participant L as fournisseur llm
    participant T as core.tools
    participant G as core.graph
    participant R as copilot.guardrail
    E->>UI: Quels tests sont affectés si l'exigence GPCA-R03 change ?
    UI->>A: question
    A->>L: question et schémas des outils
    L-->>A: appel impact(artifact = GPCA-R03)
    A->>T: impact(GPCA-R03)
    T->>G: parcours SPARQL des liens satisfies, verifies et dependsOn
    G-->>T: éléments de modèle et cas de test
    T-->>A: liste d'identifiants avec leurs liens
    A-->>UI: étape "impact" avec son entrée et sa sortie
    A->>L: résultat d'outil
    L-->>A: brouillon de réponse citant des identifiants
    A->>R: brouillon de réponse et résultats d'outils du tour
    alt chaque identifiant cité est dans les résultats d'outils
        R-->>UI: réponse
    else un identifiant n'est pas étayé
        R-->>UI: "aucun artefact à l'appui" (après une nouvelle tentative)
    end
    UI-->>E: réponse avec identifiants
```

L'identifiant `GPCA-R03` est un exemple tiré du brouillon de l'étape D2.

## Formats et fichiers

| Artefact | Format | Fichier dans le dépôt | Registres de décision |
| --- | --- | --- | --- |
| Exigences du projet | YAML, validé par JSON Schema (draft-07) | `requirements/requirements.yaml` | [ADR-0005](adr/0005-requirements-format.md) |
| Exigences du cas d'étude | YAML, validé par JSON Schema (draft-07) ; export ReqIF 1.2 (OMG) | `data/gpca/requirements.yaml`, export `data/gpca/requirements.reqif` | [ADR-0005](adr/0005-requirements-format.md) |
| Modèle du système | Notation textuelle SysML v2 (OMG) | `data/gpca/model/gpca.sysml` | [ADR-0004](adr/0004-sysml-v2-parsing.md) |
| Cas de test du cas d'étude | YAML (given, when, then), validé par JSON Schema | `data/gpca/tests/test-cases.yaml` | [ADR-0005](adr/0005-requirements-format.md), [ADR-0006](adr/0006-test-execution-target.md) |
| Résultats de test | JUnit XML, enregistrés (décision D4-RES) | `data/gpca/tests/results/` | [ADR-0006](adr/0006-test-execution-target.md) |
| Traces de référence | CSV | `data/gpca/gold-links.csv` | |
| Ontologie | OWL 2, Turtle | `ontology/digital-thread.ttl` | [ADR-0003](adr/0003-graph-store-rdflib.md) |
| Règles d'intégrité | SHACL (W3C), Turtle | `shapes/digital-thread-shapes.ttl` | [ADR-0003](adr/0003-graph-store-rdflib.md) |
| Requêtes | SPARQL 1.1 | `ontology/competency-questions/cq01.rq` à `cq05.rq`<span class="v2"> ; `cq06.rq` à `cq10.rq` depuis la version 2</span> | [ADR-0003](adr/0003-graph-store-rdflib.md) |
| Interfaces des outils | JSON Schema, un par outil | `src/digital_thread_copilot/core/tools/` | [ADR-0002](adr/0002-agent-stack-github-copilot-sdk.md) |
| Matrice de vérification | Markdown et CSV, dans les quatre blocs de la matrice du cours | `reports/vcrm.md`, `reports/vcrm.csv` (générés en CI) | |
| Registres de décision | MADR 4.0.0 | `docs/adr/` | [ADR-0000](adr/0000-use-madr.md) |

## Graphe de connaissances et ontologie

| Question | Réponse |
| --- | --- |
| Que modélise-t-il ? | Le fil numérique d'un système : les classes Requirement, ModelElement (avec PartDefinition et PortDefinition), TestCase et TestResult, toutes sous-classes d'Artifact et disjointes deux à deux ; les relations satisfies (élément de modèle vers exigence), verifies (cas de test vers exigence), dependsOn (artefact vers artefact, suivie avec un chemin de propriétés pour l'impact) et reportsOn (résultat de test vers cas de test). L'identifiant, le titre, le texte et la source viennent des termes Dublin Core (`dcterms`). |
| Dans quel langage ? | OWL 2, écrit en Turtle. Les termes sont alignés sur OSLC Requirements Management 2.1 et Quality Management 2.1 (par exemple, verifies est une sous-propriété de `oslc_qm:validatesRequirement`), et chaque terme porte le nom de la métaclasse SysML v2 dont il vient. Règles d'intégrité en SHACL : 5 node shapes. |
| Dans quel fichier ? | `ontology/digital-thread.ttl` (espace de noms `https://tsp-uc3m.github.io/digital-thread-copilot/ontology#`, préfixe `dtc`), `shapes/digital-thread-shapes.ttl` et ses jeux de données négatifs, `ontology/competency-questions/` (5 requêtes SPARQL auxquelles l'ontologie doit répondre, repli E<span class="v2"> ; 10 depuis la version 2, CQ06 à CQ10 ajoutées</span>). La page `docs/04-ontology.md` est générée à partir du fichier de l'ontologie. |
| Avec quels outils ? | rdflib (graphe et SPARQL 1.1), pySHACL (validation), dans la chaîne d'ingestion et en CI. |
| Méthodes de vérification | VerificationMethod, une classe fermée de quatre individus (Inspection, Analysis, Demonstration, Test, les méthodes de la matrice de vérification et de la bibliothèque SysML v2 `VerificationCases::VerificationMethodKind`), et la propriété hasVerificationMethod d'une exigence vers au plus une méthode, vérifiée par SHACL. Dans le brouillon de l'étape E1 depuis le 2026-11-21. |

## Composants et exigences

Matrice provisoire, à régénérer à partir de `requirements/requirements.yaml` une fois l'étape C1 dans le dépôt (l'étape F7 génère la page de traçabilité complète).

| Exigence | ingest | core.graph | core.tools | copilot.agent | copilot.guardrail | copilot.commands | llm | ui | eval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-ING-01 à FR-ING-03, ingestion des 3 types d'artefacts | x | x | | | | | | | |
| FR-KG-01, FR-KG-02, graphe et validation SHACL | x | x | | | | | | | |
| FR-TOOL-01 à FR-TOOL-05, outils déterministes | | x | x | | | | | | |
| FR-AGT-01, FR-AGT-02, réponses avec identifiants cités | | | x | x | | | x | | |
| FR-GEN-01 et FR-GEN-04, brouillon de cas de test validé avant d'être proposé | | | x | x | | x | | | |
| FR-GRD-01 à FR-GRD-04 et NFR-SEC-02, réponses fondées, écritures confirmées et journalisées | | | | x | x | x | | | |
| FR-UI-01, chat web | | | | | | | | x | |
| FR-EVAL-01 et NFR-OPS-02, métriques calculées automatiquement | | x | | x | | | x | | x |
| NFR-OPS-03, démonstration sans identifiant | | | | | | | x | | |

Extensions hors du périmètre engagé, construites seulement si le temps le permet : réingestion à chaque modification (FR-ING-04), génération d'extraits SysML v2 et de rapports de traçabilité (FR-GEN-02, FR-GEN-03), vue du sous-graphe interrogé et de la trace de bout en bout (FR-UI-02).

## Règles de conception

1. Le dépôt est la seule source de vérité : le graphe est reconstruit à partir des fichiers et n'est jamais modifié à la main.
2. Le modèle n'atteint les artefacts qu'à travers des outils ; l'agent est limité à nos outils par une liste blanche.
3. Les outils de lecture et les commandes d'écriture sont séparés ; une écriture demande la confirmation de l'ingénieur et laisse une entrée de journal.
4. Chaque réponse cite des identifiants d'artefacts qui existent dans le graphe, ou dit qu'aucun artefact ne l'étaye.
5. Le même agent tourne avec zéro outil comme configuration de référence de l'évaluation (voir le protocole d'évaluation).
6. Le modèle, le fournisseur, le point d'accès et la clé sont des paramètres d'environnement.
7. Les dépendances pointent vers le cœur : la règle de dépendance ci-dessus est vérifiée en CI, et l'interface ne contient aucune logique.

## Limites connues

- Seul le sous-ensemble de SysML v2 utilisé par le cas d'étude est analysé. L'ingestion garde les définitions de parts, les relations satisfy et les dépendances (repli G, T1-FG), <span class="v2">et depuis la version 2 les définitions de ports, les ports de chaque définition de part et les usages d'exigences (étape X16 du plan) ; les outils ne listent toujours que les définitions de parts comme éléments de modèle</span>, et l'analyseur sysmlpy 0.106.1 ne donne les noms courts des parts qu'à travers son arbre de grammaire.
- Le graphe vit en mémoire : rien n'est affirmé sur les grands modèles.
- Pas de modèle exécutable de la pompe (repli du déclencheur D, décision D4-RES) : les résultats des cas de test du cas d'étude sont enregistrés en JUnit XML comme ignorés (skipped), ingérés comme non exécutés avec leur raison (décision G3-SKIP), et renvoyés tels qu'enregistrés par l'outil d'exécution des tests.
- Les instructions propres à l'agent viennent avec le SDK et ne peuvent pas être entièrement remplacées ; leur effet fait partie de ce que mesure l'évaluation.
- Chainlit est maintenu par la communauté depuis mai 2025 ; la version est figée et la couche d'interface est gardée mince pour pouvoir être remplacée ([ADR-0007](adr/0007-user-interface-chat-framework.md)).
