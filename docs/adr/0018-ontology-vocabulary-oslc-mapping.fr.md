---
status: accepted
date: 2026-11-29
decision-makers: Ferdinand Lacroix
---

# Vocabulaire de l'ontologie : termes locaux mis en correspondance avec OSLC

## Contexte et problème

Le graphe du fil numérique (ADR-0003) a besoin d'un vocabulaire pour les exigences, les éléments du modèle, les cas de test,
les résultats de test et les liens satisfies, verifies et depends-on entre eux. L'objectif OE2 de
l'[énoncé du problème](../00-planteamiento.md) demande une ontologie en OWL 2 alignée avec OSLC RM et QM 2.1.
OSLC Requirements Management 2.1
et Quality Management 2.1 (standards OASIS) nomment déjà la plupart de ces notions, mais avec d'autres mots
et d'autres directions : OSLC appelle « validates » ce que le cours et SysML v2 appellent « verifies », et son lien satisfy
va de l'exigence vers ce qui la satisfait. Le graphe doit-il utiliser des termes locaux mis en correspondance avec OSLC, ou
directement les termes OSLC ?

## Facteurs de décision

- L'alignement avec OSLC RM et QM 2.1, demandé par l'objectif OE2.
- Les mêmes noms de relations que le cours, SysML v2 et les exigences (satisfies, verifies, depends on).
- Un domaine et un codomaine que les formes SHACL de l'étape E2 peuvent vérifier.
- Le moins de termes possible à expliquer à la soutenance.

## Options envisagées

- Termes locaux (`dtc:`) mis en correspondance avec OSLC par des liens de sous-classe, de sous-propriété et d'inverse
- Termes OSLC directement, aucune classe ni propriété locale

## Décision

Option retenue : « Termes locaux mis en correspondance avec OSLC », parce qu'elle garde les trois noms de relations du cours
et de SysML v2, donne à chaque propriété un domaine et un codomaine, et reste alignée avec OSLC par la
correspondance, que la page générée `docs/04-ontology.md` liste terme par terme.

### Conséquences

- Bien, parce que l'ingestion, les requêtes et le copilote utilisent une seule direction par lien, celle de SysML v2
  (l'élément satisfait l'exigence, le cas de test vérifie l'exigence).
- Bien, parce que les termes qu'OSLC ou Dublin Core définissent déjà (identifiant, titre, description, source,
  statut d'un résultat) sont réutilisés tels quels, sans copie locale.
- Mauvais, parce qu'un outil qui lit seulement OSLC ne voit les termes OSLC qu'après un raisonnement RDFS sur la correspondance ;
  le projet n'exécute pas ce raisonnement (les formes sont validées sans inférence, étape E2).
- Mauvais, parce que `dtc:dependsOn` n'a pas d'équivalent OSLC : OSLC RM n'a pas de lien de dépendance générique.

### Confirmation

`tests/unit/test_ontology_load.py` vérifie que chaque terme local a un label et un commentaire en anglais et
que les questions de compétence trouvent une réponse sur le graphe d'exemple ; `tests/unit/test_ontology_page.py` vérifie que
le tableau de correspondance a au moins 5 lignes et que la page est à jour.

## Avantages et inconvénients des options

### Termes locaux mis en correspondance avec OSLC

- Bien, parce que : vocabulaire du cours et de SysML v2 ; domaine et codomaine sous notre contrôle.
- Mauvais, parce que : environ 10 termes de plus à expliquer ; la correspondance doit être tenue à jour.

### Termes OSLC directement

- Bien, parce que : pas de vocabulaire local ; termes standards seulement.
- Mauvais, parce que : « validates » au lieu de « verifies » ; le lien satisfy va dans l'autre sens, donc l'ingestion et
  les requêtes l'inversent ; OSLC ne donne ni domaine ni codomaine à vérifier avec SHACL.

## Plus d'informations

- Étape E1 du plan (#38). Décidée par Ferdinand Lacroix le 2026-11-29 à partir des deux options ci-dessus, préparées avec
  un assistant d'IA (voir [Usage de l'IA](../ai-usage.md)) ; les options viennent des brouillons du 2026-11-17.
- Vocabulaires lus le 2026-11-17 : OSLC Requirements Management 2.1 (standard OASIS, 2021-06-21) et
  OSLC Quality Management 2.1 (standard OASIS, 2022-01-19).
