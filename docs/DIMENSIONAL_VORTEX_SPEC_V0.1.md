# PolyBrutus Dimensional Vortex â€” Cross-dimensional geometric correspondences

**Version:** 0.1.0  
**Date:** 2026-12-05  
**Author:** Gabriel St-Pierre  
**Status:** Phase A registry implemented and verified; bridge-discovery engine not yet implemented.

The goal is to compare two geometric representations even when their families, intrinsic dimensions or ambient dimensions differ. A bridge is a typed, measured and provenance-preserving relation; it is not a claim that an object physically travels between universes or physical dimensions.

This publication contains the Vortex specification and the verified Phase A node registry. It does not claim that bridge discovery, path composition or cycle certification are already operational.

---
## 0. Décision de conception

Le principe de totalité Ω sert de cadre général pour organiser des représentations géométriques, leurs états temporels et les relations entre elles.

Le Vortex dimensionnel est le réseau calculable de ces relations. Il ne désigne pas un passage physique entre univers ou dimensions.

**But mesurable :** sélectionner deux représentations de prismes, éventuellement issues de familles et de dimensions différentes, rechercher une ou plusieurs correspondances, quantifier ce qui est conservé ou transformé, puis produire un certificat vérifiable. Plusieurs ponts et chemins peuvent coexister.

### Hors périmètre de cette V0.1
- prétendre que Ω est une loi démontrée ;
- déduire une correspondance à partir du seul nombre de sommets ;
- confondre égalité combinatoire et égalité géométrique ;
- déclarer réversible une transformation qui a détruit de l'information ;
- matérialiser tous les sommets d'un objet D1000 ;
- prétendre modéliser un vortex physique.

## 1. Vocabulaire géométrique obligatoire

Pour chaque objet, conserver séparément les notions suivantes.

| Champ | Définition |
|---|---|
| Famille | Règle ou générateur qui a produit l'objet |
| Dimension intrinsèque d | Dimension de l'enveloppe affine de l'objet |
| Dimension ambiante m | Dimension de l'espace de coordonnées où l'objet est représenté |
| Dimension cible D | Dimension demandée au générateur, si elle est distincte |
| Structure combinatoire K | Sommets, arêtes, faces et relations d'incidence |
| Géométrie métrique | Coordonnées, distances, angles, longueurs et unités |
| État temporel | Version observée ou branche hypothétique de l'objet |

**Règle :** ne jamais enregistrer une seule valeur « dimension » si elle pourrait désigner d, m ou D. Le champ doit être nommé explicitement.

Un objet géométrique canonique est représenté par :

\[
P=(K,\ |P|,\ d,\ m,\ \mu,\ \pi)
\]

où K est la structure combinatoire, |P| sa réalisation géométrique, d sa dimension intrinsèque, m sa dimension ambiante, μ ses données métriques et π sa provenance.

Les objets symboliques de grande dimension peuvent avoir une description exacte sans liste explicite de tous leurs sommets. La représentation symbolique doit alors être déclarée comme telle.

## 4. Registre des objets et nœuds du vortex

Un nœud n'est pas seulement un nombre de dimension. Il identifie une représentation précise et versionnée.

Identité minimale d'un nœud :

- node_id : identifiant stable ;
- family_id : famille géométrique ;
- object_id : objet ou instance ;
- intrinsic_dimension ;
- ambient_dimension ;
- target_dimension : facultatif si non applicable ;
- generator_name et generator_version ;
- generator_mode et paramètres ;
- topology_ref : référence aux données d'incidence ;
- geometry_ref : coordonnées ou représentation métrique, si disponibles ;
- representation_mode : EXPLICIT ou SYMBOLIC ;
- temporal_state : OBSERVED, HISTORICAL, HYPOTHETICAL ou PREDICTED ;
- provenance : source, date, version, empreinte et méthode de génération.

Deux nœuds peuvent représenter le même objet géométrique à deux dates différentes. Ils ne doivent pas être fusionnés silencieusement.

## 5. Moteur de ponts — contrat mathématique

Un pont relie deux nœuds A et B et porte une relation entre leurs structures. Il n'exige pas que les dimensions, nombres de faces ou familles soient identiques.

La correspondance combinatoire générale est une relation :

\[
R\subseteq Cells(A)\times Cells(B)
\]

Elle peut être une bijection, une injection, une fonction partielle ou une relation plusieurs-à-plusieurs. Le type réel doit être enregistré.

### 5.1 Types de pont

1. COMBINATORIAL_ISOMORPHISM : bijection qui préserve et reflète les incidences.
2. INCIDENCE_EMBEDDING : application injective qui préserve les incidences sur le sous-ensemble déclaré.
3. PARTIAL_CORRESPONDENCE : relation partielle avec couverture mesurée.
4. METRIC_ALIGNMENT : rapprochement métrique, avec transformation de repère ou d'échelle déclarée.
5. PRODUCT_EXTENSION : relation issue d'une extension connue par produit cartésien.
6. HYBRID : combinaison explicite de plusieurs méthodes précédentes.

Un pont ne doit jamais être qualifié d'isomorphisme complet si seules quelques faces ou quelques sommets ont été rapprochés.

### 5.2 Mesures minimales du pont

Pour chaque pont, conserver un vecteur de mesures plutôt qu'un score opaque :

\[
\Sigma_{AB}=
(c_A,c_B,c_{\mathrm{inc}},\varepsilon_{\mathrm{met}},
\Delta d,\Delta I,\rho)
\]

où :

- c_A : couverture du domaine source ;
- c_B : couverture du domaine cible ;
- c_inc : taux d'incidences préservées parmi les incidences testées ;
- ε_met : résidu métrique normalisé ;
- Δd : différence de dimension intrinsèque ;
- ΔI : différences des invariants choisis ;
- ρ : statut de réversibilité.

La couverture est calculée séparément par type d'élément (sommets, arêtes, faces, cellules). On ne mélange pas des unités de comptage différentes.

Pour une correspondance de sommets φ et un facteur d'échelle λ>0 :

\[
\varepsilon_{\mathrm{met}}=
\frac{
\max_{u,v\in S}
|d_B(\phi(u),\phi(v))-\lambda d_A(u,v)|
}{
\max(\operatorname{diam}(B_{\phi(S)}),
\lambda\operatorname{diam}(A_S),\epsilon_0)
}
\]

ε₀ est un plancher numérique positif documenté. Pour une isométrie stricte, λ=1 et le résidu doit être nul dans le modèle exact, ou sous la tolérance annoncée dans le calcul numérique.

Le facteur λ doit être enregistré. Il est interdit de normaliser une différence d'échelle sans le signaler.

### 5.3 Invariants candidats

Le moteur peut comparer, selon les données réellement disponibles :

- V, E, F et vecteur f ;
- distributions des tailles de faces et des incidences ;
- degrés des sommets et adjacences ;
- caractéristique d'Euler, dans son domaine d'application ;
- distances deux à deux ;
- longueurs d'arêtes et angles ;
- rang de Gram lorsque le calcul est disponible ;
- paramètres propres au générateur et à la famille.

Un invariant n'est jamais présumé conservé. Le certificat précise : CONSERVÉ, TRANSFORMÉ, NON_COMPARABLE ou NON_MESURÉ.

## 6. Vortex — chemins et cycles

Un chemin est une suite de ponts dont les extrémités s'enchaînent :

\[
p=(e_1,e_2,\ldots,e_k)
\]

Si chaque pont porte une transformation compatible, la transformation composée est :

\[
\Phi_p=\phi_k\circ\cdots\circ\phi_2\circ\phi_1
\]

Un cycle revient à son nœud de départ. Sa transformation composée est son holonomie :

\[
H_C=\Phi_C
\]

Trois résultats sont possibles :

- EXACT_CLOSURE : H_C est l'identité sur la représentation complète et le domaine annoncé ;
- INVARIANT_CLOSURE : les invariants sélectionnés reviennent à leur valeur initiale, sans preuve d'identité complète ;
- NON_CLOSED : au moins un invariant contrôlé présente un écart supérieur à la tolérance.

Pour chaque invariant I_j :

\[
r_j(C)=
\frac{|I_j(H_C(P))-I_j(P)|}
{\max(1,|I_j(P)|)}
\]

La tolérance et la précision numérique sont enregistrées. Un retour invariant n'est jamais présenté comme une identité géométrique totale.

Les cycles partiels indiquent le sous-domaine sur lequel le retour a été vérifié.

## 7. Certificat de pont — preuve attachée à chaque relation

Chaque pont produit un certificat contenant au minimum :

- identifiants source et cible ;
- empreintes des deux représentations ;
- type de correspondance ;
- application ou relation utilisée ;
- domaines couverts et éléments non couverts ;
- dimensions intrinsèques et ambiantes ;
- invariants avant et après ;
- résidu métrique, échelle et tolérance ;
- statut d'inversibilité et inverse éventuel ;
- méthode, version du moteur et paramètres ;
- preuves reproductibles ;
- limites et statut final.

Statuts autorisés :

- CANDIDATE : proposition générée, pas encore validée ;
- VALIDATED : critères annoncés exécutés et réussis ;
- REJECTED : un critère obligatoire échoue ;
- INCONCLUSIVE : données insuffisantes ou résultat indéterminé.

VALIDATED ne signifie pas « loi universelle » : cela signifie uniquement que le contrat et les tests annoncés pour ce pont ont réussi.

## 8. Architecture logicielle proposée

| Composant | Responsabilité unique |
|---|---|
| Registry | Stocker les nœuds, versions et provenances |
| Adapter V0.1 | Lire les résultats symboliques du générateur Infinity |
| Adapter V0.2 | Lire les maillages 3D et leurs rapports |
| Canonicalizer | Produire des signatures comparables sans détruire les données sources |
| Feature Extractor | Calculer les invariants disponibles |
| Bridge Engine | Proposer et mesurer les correspondances |
| Vortex Graph | Stocker plusieurs ponts et chemins |
| Cycle Auditor | Composer les transformations et vérifier les retours |
| Certificate Store | Conserver les preuves et les statuts |

Aucun composant ne doit recalculer ou remplacer silencieusement la source d'un autre composant.

### Compatibilité avec les moteurs existants

- PolyBrutus Infinity V0.1 : générateur symbolique de polygones réguliers/irréguliers. Ses modes hyperprism et orthogonal ont des constructions distinctes ; le mode orthogonal n'est pas un hyperprisme cartésien complet.
- PolyBrutus Universal V0.2 : analyse de maillages fermés 3D et extension du maillage par produits cartésiens avec des intervalles orthogonaux.
- Les deux moteurs restent distincts. Les adaptateurs conservent le nom du moteur, sa version, son mode et la signification exacte de ses paramètres.
- Une donnée symbolique D1000 n'est jamais convertie en maillage explicite si cela exige une matérialisation massive.

## 9. Protocole d'exécution

Pipeline obligatoire :

\[
REGISTER\rightarrow NORMALIZE\rightarrow EXTRACT
\rightarrow PROPOSE\rightarrow EVALUATE
\rightarrow CERTIFY\rightarrow COMPOSE\rightarrow AUDIT
\]

1. REGISTER : enregistrer les deux nœuds et leurs empreintes.
2. NORMALIZE : vérifier unités, dimensions, repères et représentation explicite/symbolique.
3. EXTRACT : calculer uniquement les invariants supportés.
4. PROPOSE : produire zéro, un ou plusieurs ponts candidats.
5. EVALUATE : mesurer couverture, incidences, métrique et différences d'invariants.
6. CERTIFY : valider, rejeter ou déclarer indéterminé chaque candidat.
7. COMPOSE : rechercher les chemins et cycles sans effacer les alternatives.
8. AUDIT : vérifier les inverses, résidus, provenances et résultats reproductibles.

Aucune étape ne peut transformer une donnée absente en valeur supposée.

## 10. Plan de validation initial

| Test | Cas | Résultat attendu |
|---|---|---|
| T01 | Un cube comparé à une copie identique | Isomorphisme et métrique exacts |
| T02 | Cube translaté ou tourné | Équivalence métrique, repère non privilégié |
| T03 | Cube contre boîte 1×2×3 | Signature combinatoire commune, métrique distincte |
| T04 | Prismes réguliers et irréguliers à 7 côtés | Structure comparable, géométrie différenciée |
| T05 | Prisme 3D contre son produit par un intervalle | Pont d'extension avec Δd déclaré |
| T06 | Deux familles de nombres de faces différents | Correspondance partielle ou rejet motivé, jamais égalité inventée |
| T07 | Deux ponts différents entre les mêmes nœuds | Les deux candidats sont conservés |
| T08 | Pont bijectif suivi de son inverse | Retour exact sur le domaine déclaré |
| T09 | Correspondance plusieurs-vers-un | Statut LOSSY, sauf données de reconstruction conservées |
| T10 | Cycle connu A→B→A | Fermeture exacte si les inverses sont corrects |
| T11 | Cycle qui conserve seulement certains invariants | INVARIANT_CLOSURE, pas EXACT_CLOSURE |
| T12 | Branche temporelle hypothétique | Aucun résultat hypothétique promu comme observé |
| T13 | Objet symbolique D1000 | Analyse symbolique sans expansion des sommets |
| T14 | Entrée sans coordonnées métriques | Résultat topologique seulement ; métrique NON_MESURÉE |

Les tests négatifs sont aussi importants que les tests positifs. Un pont rejeté avec une raison vérifiable constitue un résultat valide.

## 11. Risques et garde-fous

| Risque | Garde-fou |
|---|---|
| Confondre même V/E/F et même géométrie | Comparer aussi distances et incidences |
| Confondre dimension cible et dimension intrinsèque | Champs distincts et obligatoires |
| Déclarer une bijection à partir d'une ressemblance | Certificat de correspondance explicite |
| Perdre de l'information dans un pont | Statut LOSSY et conservation de la provenance |
| Fermer un cycle seulement sur quelques invariants | Distinguer fermeture exacte et fermeture invariante |
| Confondre prédiction et observation | Statut temporel séparé |
| Explosion combinatoire | Recherche bornée, quotas, mode symbolique et arrêt contrôlé |
| Résultat numérique dépendant des tolérances | Tolérances, unités et méthode enregistrées |

## 12. Phases de construction

- PHASE A — Contrat et registre canonique : schéma des nœuds, dimensions, états et provenances.
- PHASE B — Adaptateurs : lecture non destructive des sorties V0.1 et V0.2.
- PHASE C — Ponts par paires : commencer par les isomorphismes, puis les correspondances partielles.
- PHASE D — Graphe vortex : plusieurs ponts et chemins conservés.
- PHASE E — Cycles : composition, inverse, fermeture exacte et fermeture invariante.
- PHASE F — Temps : versions observées, historiques et branches hypothétiques.
- PHASE G — Extension : nouveaux types de prismes et géométries après validation des phases précédentes.

Une phase ne passe à VALIDATED que si ses tests et preuves sont conservés.

## 13. Critères de fermeture de la V0.1

La spécification est prête pour l'implémentation lorsque :

1. Les notions d, m et D sont distinctes dans le schéma.
2. Les nœuds gardent la provenance du générateur et le mode exact de construction.
3. Un pont peut être exact, partiel, métrique ou hybride sans ambiguïté.
4. La métrique et la topologie sont évaluées séparément.
5. La réversibilité exige un inverse démontrable ou les données de reconstruction.
6. Les chemins multiples sont conservés.
7. Un cycle distingue identité complète et conservation d'invariants.
8. Les états hypothétiques sont séparés des états observés.
9. Les tests T01 à T14 ont des entrées, sorties attendues et preuves.
10. Les moteurs Infinity V0.1 et Universal V0.2 restent intacts.

## 14. État de départ et rollback

**SOURCE vérifiée :** fichiers README.md, README_UNIVERSAL.md, polybrutus_infinity.py, polybrutus_universal.py, résultats de tests et checkpoint V0.2 présents dans D:\PolyBrutus_Infinity.

**INCONNU :** dépôt Git non détecté à la racine D:\PolyBrutus_Infinity lors du contrôle du 2026-12-05. Aucun commit n'est revendiqué.

**Écriture prévue :** nouveaux documents de spécification uniquement. Aucun fichier Python existant ne doit être modifié pendant cette phase.

**Rollback :** retirer les nouveaux documents de spécification seulement ; les moteurs, exemples et rapports antérieurs ne sont pas touchés.

**Prochaine action unique :** valider le contrat mathématique et le schéma de données, puis implémenter PHASE A dans un nouveau module isolé.
