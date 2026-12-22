# digital-thread-copilot

Copilote d'ingénierie fondé sur l'IA générative qui interroge le fil numérique d'un système (exigences, modèle SysML v2 et tests), représenté comme graphe de connaissances, et agit dessus.

!!! v2-legend "Version 2"
    Le projet a été livré et soutenu en version 1.0.0. Une version 2 a ensuite été construite à partir de celle-ci et publiée en 2.0.0. Pour que le contenu livré reste reconnaissable, tout ce qui est ajouté pour la version 2 est affiché en <span class="v2">bleu-vert (teal)</span> :

    - une page ajoutée pour la version 2 a son titre, sa barre d'en-tête et son entrée du menu en bleu-vert, avec la marque <span class="md-status md-status--v2" title="Ajouté après la soutenance (version 2)"></span> à côté ;
    - une section du menu en bleu-vert ne contient que des pages de la version 2 ;
    - sur une page plus ancienne, un paragraphe, un titre ou une cellule en bleu-vert a été ajouté pour la version 2.

    Tout le reste est le contenu livré pour la soutenance. Ce que change la version 2 est listé dans [Améliorations après la soutenance](process/v2-after-defense.md), et ses mesures sont dans [Résultats de la version 2](evaluation/v2-results.md).

!!! v3-legend "Version 3 en construction"
    La version 3 suit la même convention en <span class="v3">bordeaux</span> : une page nouvelle est entièrement en bordeaux, avec son entrée du menu, et un texte ajouté à une page plus ancienne est en bordeaux. Les trois versions sont résumées dans le [Résumé](summary/index.md), où chaque page a la couleur de la version qu'elle décrit.

## Hypothèse

Si les questions de traçabilité, d'impact et de couverture sur un fil numérique sont traitées par un copilote LLM limité à des outils déterministes sur un graphe de connaissances des artefacts, alors ses réponses citent les bons artefacts avec un rappel (recall) et une précision d'au moins 0,90 et un taux d'hallucination d'au plus 5 %, et avec un rappel significativement plus élevé que celui du même LLM recevant tous les artefacts sous forme de texte dans son contexte, sans graphe ni outils (test apparié sur les mêmes questions, p < 0,05).

## Objectif général

Développer un copilote d'ingénierie fondé sur l'IA générative qui interroge un fil numérique représenté comme graphe de connaissances et agit dessus, pour que les questions de traçabilité et d'impact reçoivent des réponses rapides, exhaustives et fondées sur les artefacts du projet.

Voir l'[énoncé du problème](00-planteamiento.md) complet.

## Équipe

Ferdinand Lacroix, Elio Bonnenfant, Séléné Colle Conte. Cours : Digitalización de Ingeniería de Sistemas Complejos, UC3M (2026-2027).

!!! note "Langues"
    Toutes les pages écrites à la main sont traduites. Les pages générées, l'état de l'art et l'usage de l'IA s'affichent en anglais, qui est la version de référence ([ADR-0019](adr/0019-translations-every-hand-written-page.md)).
