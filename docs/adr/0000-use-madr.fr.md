---
status: proposed
date: 2026-11-16
decision-makers: Ferdinand Lacroix, Elio Bonnenfant, Séléné Colle Conte
---

# Utiliser les Markdown Architectural Decision Records

## Contexte et problème

L'énoncé du projet demande une documentation versionnée dans le dépôt, traçable et reliée entre exigences, registres de décision, composants et tests (PROYECTO_FINAL.pdf, p. 9 à 10). L'équipe prend des décisions de périmètre, de méthode et d'architecture qui doivent rester lisibles par les évaluateurs et par chaque membre. Quel format utilisons-nous pour les consigner ?

## Facteurs de décision

- Les registres vivent dans le dépôt, à côté du code, et sont relus dans les pull requests.
- Un registre montre les options envisagées, pas seulement celle retenue.
- Les registres peuvent être liés depuis les exigences, les composants et les tests, et listés automatiquement.
- Le format coûte peu à apprendre et à écrire.

## Options envisagées

- MADR 4.0.0 (Markdown Architectural Decision Records)
- Registres de décision courts dans le style de M. Nygard (contexte, décision, statut, conséquences)
- Un seul tableau de journal des décisions dans la documentation

## Décision

Option retenue : « MADR 4.0.0 », parce que c'est du Markdown simple que notre site de documentation construit déjà, et parce que ses sections pour les facteurs de décision et les options envisagées obligent chaque registre à énoncer les alternatives et les raisons, ce que les deux autres options laissent à l'auteur.

### Conséquences

- Bien, parce que les décisions, les options et les raisons sont relues comme du code et font partie du dépôt livré.
- Mauvais, parce qu'écrire les options prend plus de temps qu'une ligne de journal ; les décisions courtes peuvent n'utiliser que les sections obligatoires.

### Confirmation

Ce registre est accepté quand la pull request qui l'ajoute est approuvée par les décideurs. Ensuite, les relecteurs vérifient dans chaque pull request qu'un changement de périmètre, de méthode ou d'architecture s'accompagne d'un registre qui suit le modèle.

## Avantages et inconvénients des options

### MADR 4.0.0

- Bien, parce que le modèle a des sections dédiées aux facteurs de décision, aux options envisagées et à leurs avantages et inconvénients.
- Bien, parce que c'est du Markdown simple avec des métadonnées dans le front matter, que le générateur du site lit sans plugin.
- Mauvais, parce qu'un registre complet est plus long à écrire.

### Registres courts dans le style de M. Nygard

- Bien, parce qu'un registre est court.
- Mauvais, parce que les options rejetées ne font pas partie de la structure.

### Tableau unique de journal des décisions

- Bien, parce que toutes les décisions sont visibles sur une seule page.
- Mauvais, parce qu'une ligne ne peut pas contenir le contexte et la comparaison des options, et les modifications simultanées d'un même tableau entrent en conflit dans les pull requests.

## Plus d'informations

Modèle : MADR 4.0.0, publié le 2024-09-17. Source : https://adr.github.io/madr/, consultée le 2026-11-16.

Comment nous l'appliquons :

- Sections obligatoires : Context and Problem Statement, Considered Options, Decision Outcome. Les autres sections du modèle sont facultatives et gardent l'ordre du modèle.
- Métadonnées utilisées : `status`, `date`, `decision-makers` ; `consulted` et `informed` quand elles s'appliquent. Les champs `parent`, `nav_order` et `title` du modèle configurent un autre thème de site et ne sont pas utilisés.
- Le statut est l'un de proposed, accepted, rejected, deprecated, superseded by ADR-NNNN.
- Les fichiers sont nommés `NNNN-title-with-dashes.md`, numérotés à la suite à partir de 0000.
- Écart par rapport au modèle : les registres sont rangés dans `docs/adr/`, pas dans `docs/decisions/`, pour correspondre au nom utilisé dans l'énoncé du cours et dans notre plan.
- Un registre cite les identifiants d'exigences qu'il concerne une fois les exigences dans le dépôt.

La première décision consignée avec ce format est le [cadrage du projet](0001-project-framing.md).
