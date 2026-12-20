---
status: accepted
date: 2026-11-21
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Architecture : style hexagonal avec des patrons de conception nommés

## Contexte et problème

Lors de la validation des objectifs le 2026-11-19, le professeur a demandé une architecture plus concrète : sur quoi elle repose et quels patrons de conception elle suit, par leur nom. L'énoncé demande aussi une architecture explicite, définie en termes de standards (PROYECTO_FINAL.pdf, p. 8). Le système mélange une partie déterministe (artefacts, graphe, outils) et une partie générative (agent, fournisseur de modèle), et plusieurs de ses choix peuvent changer tard : formats d'entrée, fournisseur de modèle, interface utilisateur.

## Facteurs de décision

- Le cœur déterministe ne doit dépendre ni d'un format de fichier, ni d'un fournisseur de modèle, ni de l'interface, pour que l'[ADR-0005](0005-requirements-format.md), l'[ADR-0007](0007-user-interface-chat-framework.md) et l'[ADR-0010](0010-llm-access-and-replay-mode.md) puissent changer sans toucher aux outils.
- Les outils et le graphe doivent être testables sans aucun modèle.
- Chaque patron nommé doit être visible dans un paquet et vérifiable ; pas de patron sans un composant qui en a besoin (équipe de 3, jusqu'au 2026-12-10).

## Options envisagées

- Architecture en couches (interface, application, domaine, infrastructure)
- Architecture hexagonale (ports et adaptateurs), avec des patrons de conception nommés au niveau des composants
- Conventions de la pile de l'agent seulement, pas de style explicite

## Décision

Option retenue : « Architecture hexagonale (ports et adaptateurs), avec des patrons de conception nommés au niveau des composants », parce qu'elle place le graphe et les outils au centre et chaque format, fournisseur et interface au bord, exactement là où le projet attend du changement ; une architecture en couches laisserait le domaine dépendre de l'infrastructure en dessous, et l'absence de style explicite ne donnerait rien à vérifier au jury.

Patrons et où ils s'appliquent :

| Patron | Source | Où il s'applique | Paquet |
| --- | --- | --- | --- |
| Architecture hexagonale (ports et adaptateurs) | Cockburn, 2005 | Tout le système : le cœur définit des ports (protocoles Python) ; l'ingestion, l'export, le fournisseur de modèle et l'interface sont des adaptateurs | tous |
| Pipes and Filters | Buschmann et al., 1996 | Ingestion : lire, convertir en RDF, valider avec SHACL, charger dans le graphe ; chaque filtre est une fonction avec une entrée et une sortie | `ingest` |
| Adapter | Gamma et al., 1994 | Un adaptateur d'entrée par format d'artefact (exigences YAML, texte SysML v2, cas de test YAML, résultats JUnit XML) et un adaptateur de sortie (ReqIF 1.2) | `ingest`, `export` |
| Repository | Fowler, 2002 ; Evans, 2003 | Accès au graphe : les outils demandent des artefacts et des liens par un objet qui exécute les requêtes SPARQL ; aucun outil ne manipule de triplets | `core` |
| ReAct (raisonner et agir) | Yao et al., 2023 | Boucle de l'agent : le modèle raisonne, appelle un outil, lit son résultat, puis répond ; exécutée par le GitHub Copilot SDK ([ADR-0002](0002-agent-stack-github-copilot-sdk.md)) | `copilot` |
| Chain of Responsibility | Gamma et al., 1994 | Garde-fou sur les réponses : une chaîne ordonnée de validateurs (identifiants cités présents dans les résultats d'outils du tour, puis le repli de l'[ADR-0016](0016-guardrail-against-ungrounded-identifiers.md), encore proposé) | `copilot` |
| Command | Gamma et al., 1994 | Actions d'écriture : chacune est un objet montré à l'ingénieur, exécuté seulement après confirmation et journalisé (FR-GRD-02, FR-GRD-04) | `copilot` |
| Strategy | Gamma et al., 1994 | Fournisseur de modèle choisi par configuration : modèle réel ou replay de réponses enregistrées ([ADR-0010](0010-llm-access-and-replay-mode.md)) | `llm` |

Organisation des paquets sous `src/digital_thread_copilot/` et règle de dépendance :

| Paquet | Rôle | Peut importer |
| --- | --- | --- |
| `core` | Repository du graphe, outils, ports | rien du projet (rdflib, pySHACL seulement) |
| `ingest` | Pipeline d'ingestion et adaptateurs d'entrée | `core` |
| `export` | Adaptateur de sortie ReqIF 1.2 | `core` |
| `copilot` | Boucle de l'agent, validateurs du garde-fou, commandes d'écriture | `core` |
| `llm` | Fournisseurs réel et replay | `copilot` (son port) |
| `ui` | Handlers Chainlit seulement | `copilot` |

### Conséquences

- Bien, parce que les outils et le graphe sont testés sans modèle, et que le fournisseur replay rend l'agent testable en CI.
- Bien, parce qu'un changement de format, de fournisseur ou d'interface reste dans un seul adaptateur.
- Bien, parce que l'architecture peut être montrée au jury sous la forme d'un court tableau dont chaque ligne renvoie à du code.
- Mauvais, parce que les ports et les adaptateurs ajoutent quelques interfaces dont un petit système pourrait se passer.
- Mauvais, parce que les patrons doivent être maintenus dans le code : un raccourci (un outil qui lit un fichier, l'interface qui appelle le graphe) casse la promesse.

### Confirmation

Dès le premier code du bloc G : l'organisation des paquets ci-dessus existe, et un contrat import-linter en CI fait respecter la colonne « Peut importer » (en particulier : `core` n'importe aucun de `ingest`, `export`, `copilot`, `llm`, `ui`). La page de l'architecture (`docs/02-architecture.md`) liste chaque patron avec son paquet. Ce registre est accepté quand la pull request qui l'ajoute est approuvée par les décideurs.

## Avantages et inconvénients des options

### Architecture en couches (interface, application, domaine, infrastructure)

- Bien, parce que : largement connue ; simple à expliquer.
- Mauvais, parce que : le domaine dépend de la couche d'infrastructure en dessous ; les formats et le fournisseur ne sont pas isolés par construction.

### Architecture hexagonale (ports et adaptateurs), avec des patrons de conception nommés au niveau des composants

- Bien, parce que : isole le cœur déterministe ; chaque changement attendu par le projet est un adaptateur.
- Mauvais, parce que : plus d'interfaces ; la règle doit être imposée pour rester vraie.

### Conventions de la pile de l'agent seulement, pas de style explicite

- Bien, parce que : le moins de code.
- Mauvais, parce que : rien à montrer ni à vérifier ; ne répond pas à la demande du professeur.

## Plus d'informations

- Décidée par Ferdinand Lacroix le 2026-11-21 à partir des options ci-dessus, qui ont été préparées avec un assistant d'IA (voir [Usage de l'IA](../ai-usage.md)) ; l'ensemble des patrons corrige une première proposition qui mettait la confirmation d'écriture dans la chaîne du garde-fou (Command est utilisé pour cela à la place).
- Description de l'architecture : termes de l'ISO/IEC/IEEE 42010:2022 (parties prenantes, préoccupations, vues) ; diagrammes aux niveaux du modèle C4 (contexte, conteneurs, composants) et une vue dynamique, dans `docs/02-architecture.md`.
- Références, vérifiées selon la règle R1 par Ferdinand Lacroix le 2026-11-22 sur les pages de l'éditeur, de l'auteur ou du standard : A. Cockburn, "Hexagonal architecture", HaT Technical Report 2005.02, 2005 ; F. Buschmann et al., Pattern-Oriented Software Architecture, vol. 1, Wiley, 1996 ; E. Gamma, R. Helm, R. Johnson, J. Vlissides, Design Patterns, Addison-Wesley, 1994 ; M. Fowler, Patterns of Enterprise Application Architecture, Addison-Wesley, 2002 ; E. Evans, Domain-Driven Design, Addison-Wesley, 2003 ; S. Yao et al., "ReAct: Synergizing Reasoning and Acting in Language Models", ICLR 2023, arXiv:2210.03629 ; ISO/IEC/IEEE 42010:2022 ; S. Brown, The C4 model, https://c4model.com.
- Exigences concernées : FR-ING-01 à FR-ING-03, FR-TOOL-01 à FR-TOOL-05, FR-AGT-01, FR-GRD-01 à FR-GRD-04, FR-UI-01, NFR-OPS-03.
