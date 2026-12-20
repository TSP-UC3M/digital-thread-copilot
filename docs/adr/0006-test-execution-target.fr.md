---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Exécution des tests : petit modèle de référence exécutable

## Contexte et problème

Le copilote doit agir par des outils, dont l'exécution des tests (PROYECTO_FINAL.pdf, p. 7). Les artefacts GPCA publiés donnent des modèles et du matériel de vérification, pas un système exécutable.

## Facteurs de décision

- Une vraie exécution soutient la démonstration et le vote du jury.
- Le code qui n'est pas le copilote doit rester petit.

## Options envisagées

- Petit modèle de référence exécutable du comportement de la pompe
- Cas de test avec résultats enregistrés seulement

## Décision

Option retenue : « Petit modèle de référence exécutable du comportement de la pompe », parce qu'un succès ou un échec calculé fait de l'outil d'exécution des tests une action et non une consultation ; le modèle est limité aux comportements des 12 exigences retenues.

### Conséquences

- Bien, parce qu'une commande exécute tous les cas de test et affiche succès ou échec pour chacun (étape D4).
- Mauvais, parce que le modèle de référence est le nôtre, pas celui qui est publié ; c'est une menace à la validité du cas d'étude.

### Confirmation

Étape D4 : une commande exécute les 12 cas de test. Repli par le déclencheur du bloc D le 2026-11-27 : résultats enregistrés seulement. Ce registre est accepté quand la pull request qui l'ajoute est approuvée par les décideurs.

### Mise à jour du 2026-11-29 : repli appliqué

Le déclencheur du bloc D était vrai lors de sa vérification (décision T1-FD du journal de travail) : aucun modèle
exécutable n'a été écrit. L'étape D4 enregistre donc seulement les résultats (option « Cas de test avec résultats
enregistrés seulement ») : `data/gpca/tests/test-cases.yaml` contient les 12 cas de test, et
`data/gpca/tests/results/results-2026-11-29.xml` (JUnit XML) enregistre chacun comme ignoré, avec la
raison, le membre qui l'a enregistré et la date. Aucun résultat n'est inventé, donc le cas d'étude n'a aucun test
réussi ou échoué ; l'outil d'exécution des tests du copilote lit des résultats enregistrés et ne les calcule pas.
Un modèle de référence exécutable fait partie des améliorations après la soutenance.

### Mise à jour du 2026-12-06 : modèle de référence écrit (décision T7-A)

Ferdinand Lacroix a annulé le repli du bloc D (décision T7-A, 2026-12-06) ; la mise à jour du 2026-11-29
est remplacée. L'option retenue est maintenant appliquée :

- `data/gpca/reference_model/` : un petit modèle discret de la pompe (`pump.py`), limité aux modes et
  comportements des exigences du cas d'étude, ses paramètres (`parameters.yaml`) et un scénario
  par cas de test (`runner.py`). Les valeurs viennent du document d'exigences GPCA (source S1) quand S1 en donne
  une : tolérance du débit maximal 20 % et débit garde-veine 0,1 ml/h. S1 laisse ouverts le volume du
  réservoir vide, les limites de bulles d'air et les limites de la base de médicaments : ce sont des hypothèses de l'équipe,
  marquées comme telles dans `parameters.yaml`. Les débits sont des fractions exactes, donc une valeur à une limite est comparée
  exactement.
- `python scripts/gpca_run_tests.py` exécute les 12 cas de test et écrit
  `data/gpca/tests/results/results-computed.xml` (JUnit XML, sans date, donc une nouvelle exécution sur le même commit
  donne le même fichier) ; `--check`, lancé par les tests unitaires, échoue si le fichier commité diffère d'une nouvelle
  exécution. Un résultat est calculé, jamais écrit à la main. Sur le commit de cette mise à jour, les 12 cas de test réussissent.
- L'outil d'exécution des tests (FR-TOOL-04) exécute les cas de test liés à chaque appel par le port
  `TestExecutor` du cœur ; la racine de composition branche l'adaptateur du modèle de référence. Sans
  exécuteur (un graphe construit à la main), l'outil renvoie le résultat enregistré dans le graphe et le dit.
- `results-2026-11-29.xml` reste l'enregistrement des exécutions mesurées de l'évaluation, qui ont été faites avec lui
  (`eval/run.py`) ; le copilote n'ingère que `results-computed.xml`.

La conséquence « le modèle de référence est le nôtre » reste vraie : le modèle réussit parce qu'il a été écrit à partir des
mêmes exigences que les cas de test ; un succès montre que les cas de test et le modèle concordent, pas qu'une vraie pompe
le fait.

## Avantages et inconvénients des options

### Petit modèle de référence exécutable du comportement de la pompe

- Bien, parce que : les tests s'exécutent vraiment ; succès ou échec est calculé.
- Mauvais, parce que : plus de code en dehors du copilote.

### Cas de test avec résultats enregistrés seulement

- Bien, parce que : environ 1,5 h de moins.
- Mauvais, parce que : « l'exécution des tests » devient une consultation.

## Plus d'informations

- Identifiant de la décision dans le plan du projet : T7. Décidée par Ferdinand Lacroix le 2026-11-15 à partir des options ci-dessus, qui ont été préparées avec un assistant d'IA (voir [Usage de l'IA](../ai-usage.md)).
- Exigences concernées : FR-ING-03, outil d'exécution des tests parmi FR-TOOL-01 à FR-TOOL-04. Les identifiants sont ceux des exigences du projet v3 de la Practica 1 ; ils sont mis à jour à l'étape C1.
