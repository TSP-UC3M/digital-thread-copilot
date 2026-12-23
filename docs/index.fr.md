# digital-thread-copilot

Un copilote qui répond aux questions d'un ingénieur sur un système à partir de ses exigences, de son modèle SysML v2 et de ses tests, et qui cite les artefacts exacts sur lesquels repose chaque réponse.

![Le chat web répond à une question sur le capteur de débit d'une pompe à perfusion : trace, artefacts cités et dessin des liens](images/web-chat-subgraph-trace.png)

*Question : de quelles exigences le composant GPCA-ME09 est-il responsable ? Le chat liste les liens suivis et les artefacts cités, puis les dessine.*

Le modèle de langage ne lit jamais les fichiers du projet. Il appelle des outils fixes sur un graphe de connaissances des artefacts, et un identifiant qu'aucun outil n'a renvoyé est refusé.

<div class="home-buttons" markdown>

[Voir les résultats](summary/index.md){ .md-button .md-button--primary }
[Essayer](user-guide.md){ .md-button }
[Comment ça marche](02-architecture.md){ .md-button }

</div>

## Ce qui a été mesuré { data-search-exclude }

Version 2, avec le modèle qwen3:8b sur un ordinateur local :

| Questions | Rappel | Précision | Hypothèse |
| --- | --- | --- | --- |
| 20 questions gelées, pompe à perfusion de 12 exigences | 1,000 | 0,976 | Acceptée |
| 20 questions, la même pompe agrandie à 60 exigences | 0,907 | 0,927 | Acceptée |
| 10 questions held-out, non utilisées pour régler la version 2 | 0,833 | 0,906 | **Non acceptée** |

Le rappel est la part des artefacts attendus que la réponse cite ; la précision est la part des artefacts cités qui sont corrects. Les 20 questions gelées ont aussi servi à corriger l'agent, leurs chiffres peuvent donc être optimistes. Les questions held-out sont peu nombreuses, et tout porte sur une seule pompe à perfusion : [comment lire les chiffres](summary/index.md#comment-lire-les-chiffres).

La [version 3](summary/v3.md) teste le copilote dans un autre domaine, sur un projet bien plus grand et avec deux modèles de langage. Ses exécutions sont en cours et il n'y a pas encore de résultat.

## Le projet

Ferdinand Lacroix, Elio Bonnenfant et Séléné Colle Conte ont construit la version 1 pour le cours Digitalización de Ingeniería de Sistemas Complejos, UC3M (2026-2027), et l'ont soutenue le 2026-12-10. <span id="hypothese"></span><span id="objectif-general"></span><span id="equipe"></span>L'hypothèse et les objectifs sont dans l'[énoncé du problème](00-planteamiento.md).

## Couleurs du site { data-search-exclude }

!!! v2-legend "Version 2"
    Ce que la version 2 a ajouté après la soutenance est en <span class="v2">bleu-vert (teal)</span> : une page entière et son entrée du menu, avec la marque <span class="md-status md-status--v2" title="Ajouté après la soutenance (version 2)"></span>, ou un texte sur une page plus ancienne. Voir [ce qu'elle change](process/v2-after-defense.md).

!!! v3-legend "Version 3 en construction"
    La version 3 fait de même en <span class="v3">bordeaux</span>. Tout le reste est le contenu livré pour la soutenance, sauf cette page d'accueil, la vue d'ensemble du [Résumé](summary/index.md) et la première page de chaque section du menu, qui couvrent les trois versions.

!!! note "Langues"
    Toutes les pages écrites à la main sont traduites. Les pages générées, l'état de l'art et l'usage de l'IA s'affichent en anglais, qui est la version de référence ([ADR-0019](adr/0019-translations-every-hand-written-page.md)).
