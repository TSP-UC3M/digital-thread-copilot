---
status: accepted
date: 2026-12-20
decision-makers: Ferdinand Lacroix
---

<div class="v2" markdown>

# Traductions : toutes les pages écrites à la main

## Contexte et problème

L'[ADR-0009](0009-translations-scope.md) ne gardait le français et l'espagnol que pour la page d'accueil et
l'énoncé du problème, pour ne pas tripler le coût de chaque modification avant la livraison. Après la soutenance,
le projet n'a plus d'échéance et les pages changent moins souvent : les lecteurs des sites français et espagnol
peuvent donc avoir tout le site dans leur langue. Certaines pages ne peuvent pas être traduites à la main : elles
sont générées par un script et vérifiées égales à sa sortie.

## Facteurs de décision

- L'anglais reste la langue de référence du dépôt.
- Une page générée doit rester égale à son générateur (`--check` en CI).
- Règle A4-T du projet : aucun contenu d'un article de recherche n'est donné à une IA.
- `docs/ai-usage.md` est un registre figé du cours (aucune nouvelle ligne après la soutenance).

## Options envisagées

- Toutes les pages écrites à la main en français et en espagnol
- Toutes les pages, générateurs compris
- Les pages principales seulement (accueil, sections 00 à 05, guide utilisateur, cas d'étude)

## Décision

Option retenue : « Toutes les pages écrites à la main en français et en espagnol », décidée par Ferdinand
Lacroix le 2026-12-20, parce qu'elle donne aux lecteurs toute l'explication du projet sans modifier les
générateurs.

Pages gardées en anglais (les sites français et espagnol affichent le texte anglais, `fallback_to_default`) :

- les pages générées : `03-requirements.md`, `04-ontology.md`, `05-evaluation.md`, `case-study.md`,
  `traceability.md`, `verification-report.md`, `quality.md`, `process/backlog.md`, `adr/index.md`, les pages de
  résultats générées de `docs/evaluation/` et les pages de référence construites à partir des docstrings ;
- l'état de l'art (`01-state-of-the-art/`, `reading-notes/`), écrit à partir des articles (règle A4-T) ;
- `ai-usage.md`, registre figé.

### Conséquences

- Bien, parce que les sites français et espagnol expliquent tout le projet.
- Bien, parce que les identifiants, les nombres, le code et les noms de fichiers restent identiques dans toutes
  les langues.
- Mauvais, parce qu'une modification d'une page traduite coûte trois modifications ;
  `scripts/check_translations.py` signale une traduction plus ancienne que sa source.
- Neutre : une traduction suit la couleur de sa source anglaise (une page de la version 1 garde les couleurs de
  la version 1) ; seul le texte ajouté pour la version 2 est en bleu-vert.

### Confirmation

`python -m mkdocs build --strict` passe avec toutes les pages traduites, et `python scripts/check_translations.py`
ne signale aucune traduction plus ancienne que sa source.

## Avantages et inconvénients des options

### Toutes les pages écrites à la main en français et en espagnol

- Bien, parce que : toute l'explication du projet en trois langues.
- Mauvais, parce que : environ trois fois le coût d'une modification de ces pages.

### Toutes les pages, générateurs compris

- Bien, parce que : un site entièrement traduit.
- Mauvais, parce que : chaque générateur et ses tests changent, et les vérifications des pages générées
  tournent trois fois.

### Les pages principales seulement

- Bien, parce que : plus petit.
- Mauvais, parce que : la conception, le processus et l'évaluation restent en anglais.

## Plus d'informations

- Remplace l'[ADR-0009](0009-translations-scope.md).

</div>
