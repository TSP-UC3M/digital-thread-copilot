---
status: accepted
date: 2026-12-03
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Garde-fou contre les réponses qui citent des identifiants sans preuve d'un outil

## Contexte et problème

Dans le spike, un outil disponible n'était pas toujours appelé (1 cas sur 3 avec le raisonnement activé), et la réponse inventait alors des identifiants d'artefacts. L'objectif OE4 exige que chaque réponse cite des identifiants existants.

## Facteurs de décision

- Un identifiant inventé ne doit jamais atteindre l'utilisateur.
- La règle ne doit pas dépendre d'un fournisseur de modèle.
- La métrique d'hallucination doit encore mesurer l'approche : elle est calculée avant et après le garde-fou.

## Options envisagées

- (a) Rejeter une réponse qui contient des identifiants quand aucun outil n'a été appelé dans le tour
- (b) Rejeter une réponse sauf si chaque identifiant qu'elle cite apparaît dans les résultats d'outils du même tour
- (c) Forcer un appel d'outil par l'API du modèle
- (d) En cas de rejet, réessayer une fois avec une instruction explicite, puis renvoyer la réponse fixe « aucun artefact à l'appui »

## Décision

Option retenue : (b) combinée avec (d) (décision H3-G, Ferdinand Lacroix, 2026-12-02). Une réponse n'est acceptée que si chaque identifiant qu'elle cite apparaît dans les résultats des outils appelés dans le même tour ; sinon l'agent est interrogé une fois de plus, avec une instruction qui nomme les identifiants rejetés, et si cette réponse est aussi rejetée, la réponse fixe « No supporting artifact found. » est renvoyée. Une réponse doit aussi citer au moins un identifiant ou être la réponse fixe (FR-AGT-02), donc une question hors périmètre se termine par la réponse fixe (FR-GRD-03). (a) seule n'est pas retenue parce qu'elle laisse passer un identifiant inventé à côté d'un vrai appel d'outil ; (c) est exclue parce que le point d'accès local n'a pas de `tool_choice`.

Les vérifications sont une chaîne de validateurs (Chain of Responsibility, [ADR-0017](0017-architectural-style-and-design-patterns.md)) dans `copilot.guardrail` : une réponse cite un identifiant, puis chaque identifiant cité est dans les résultats d'outils réussis de son tour. Un identifiant renvoyé par un outil existe dans le graphe, donc la chaîne fait aussi respecter FR-GRD-01. La confirmation d'écriture n'est pas dans cette chaîne : c'est le patron Command de `copilot.commands`.

### Conséquences

- Bien, parce qu'un identifiant qu'aucun outil n'a renvoyé dans le tour n'atteint jamais l'utilisateur, quel que soit le fournisseur du modèle.
- Bien, parce que la réponse brute de chaque tour est gardée, donc l'évaluation lit la précision et le taux d'hallucination avant le garde-fou et les présente après lui.
- Mauvais, parce qu'une réponse rejetée coûte un appel de modèle de plus ; une question sans artefact à l'appui en coûte toujours deux.
- Mauvais, parce qu'un identifiant que l'utilisateur a écrit dans la question et que le modèle répète est rejeté quand aucun outil ne l'a renvoyé dans le tour.
- Le garde-fou s'applique au copilote seulement : les configurations de référence de l'évaluation n'ont pas d'outil, donc leurs réponses sont mesurées brutes.

### Confirmation

Sous le déclencheur H (décision H3-T), 3 des 5 tests de l'étape H3 sont écrits : une réponse qui cite un identifiant inexistant est bloquée (FR-GRD-01), sans confirmation le dépôt est inchangé (FR-GRD-02), et une question hors périmètre reçoit la réponse fixe (FR-GRD-03). FR-GRD-04 et NFR-SEC-02 restent des emplacements réservés (En cours dans la matrice de vérification). Le test fonctionnel de fumée vérifie que les 5 réponses enregistrées de l'étape H2 passent le garde-fou au premier tour.

## Avantages et inconvénients des options

### (a) Rejeter une réponse qui contient des identifiants quand aucun outil n'a été appelé dans le tour

- Bien, parce que : simple.
- Mauvais, parce que : laisse passer un identifiant inventé à côté d'un vrai appel d'outil.

### (b) Rejeter une réponse sauf si chaque identifiant qu'elle cite apparaît dans les résultats d'outils du même tour

- Bien, parce que : couvre (a) et les inventions partielles.
- Mauvais, parce que : demande une extraction fiable des identifiants de la réponse.

### (c) Forcer un appel d'outil par l'API du modèle

- Bien, parce que : pas de vérification après coup.
- Mauvais, parce que : pas portable : le point d'accès local utilisé dans le spike ne prend pas en charge `tool_choice`.

### (d) En cas de rejet, réessayer une fois avec une instruction explicite, puis renvoyer la réponse fixe « aucun artefact à l'appui »

- Bien, parce que : récupère certaines réponses.
- Mauvais, parce que : un appel de modèle de plus dans le pire des cas.

## Plus d'informations

- Identifiant de la décision dans le plan du projet : H3-G. Soumise à l'équipe le 2026-11-16 ; décidée le 2026-12-02 ; statut passé à accepté dans la pull request de l'étape H3.
- Exigences concernées : FR-GRD-01 à FR-GRD-04, NFR-SEC-02. Les identifiants sont ceux des exigences du projet v3 de la Practica 1 ; ils sont mis à jour à l'étape C1.
