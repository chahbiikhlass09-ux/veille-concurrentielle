# Couche Intelligence (membre 4) — tendances et SWOT LLM

## Objectif

La couche Intelligence transforme les données traitées en analyses utilisables :
- tendances hebdomadaires et évolution des mots-clés (I1–I4) ;
- SWOT proposé par un modèle de langage (LLM) à partir d'articles associés à un concurrent.

Les données chiffrées sont calculées en Python, **pas par le LLM**.
Le LLM est optionnel. Aucune clé API n'est enregistrée dans le dépôt.

## Fonctions et format

`keyword_trends_by_week(docs)` : `{"2026-W50": {"IA": 2}}`.

`complete_weekly_trends(trends)` : ajoute les semaines et mots-clés absents avec 0,
y compris au passage de l'année ISO.

`weekly_trend_changes(trends, stable_threshold_pct=20.0)` :
pour chaque mot-clé et chaque semaine :
`count`, `previous_count`, `change`, `pct_change`, `status`.
Les statuts sont `initial`, `hausse`, `baisse` et `stable`.
La variation en pourcentage vaut `None` si la référence est nulle.
Le seuil 20 % est **une proposition à valider en équipe**.

`generate_competitor_swot(competitor, documents)` produit :
- les quatre catégories `strengths`, `weaknesses`, `opportunities`, `threats` ;
- pour chaque observation, une phrase et des `source_ids` ;
- un dictionnaire des titres et URLs des sources ;
- `requires_human_review: true`.

Les références de sources sont vérifiées **structurellement** ; cela ne prouve
pas que l'analyse du LLM soit vraie. Toute proposition doit être relue.

## Tests (sans accès Internet ni modèle)

Depuis la racine du projet :

```powershell
python -m pytest tests/test_intelligence.py tests/test_intelligence_trends.py tests/test_llm_swot.py -q
python -m pytest
```

## Essai avec un LLM local (facultatif)

Installer Ollama : https://ollama.com/. Puis :

```powershell
ollama pull llama3.2
```

Le serveur doit écouter sur `http://127.0.0.1:11434`.

```python
from src.intelligence.llm_swot import EvidenceDocument, generate_competitor_swot

doc = EvidenceDocument(
    id="exemple-1",
    url="https://example.org/article",
    title="Exemple fictif",
    content="La société Acme annonce une batterie plus durable.",
    competitor="Acme",
)
print(generate_competitor_swot("Acme", [doc]))
```

Il s'agit de données **fictives**, uniquement pour démonstration.

## Intégration restante avec le groupe

- Membre 1 : exposer la lecture des `ProcessedBundle` depuis `src/storage/database.py`.
- Membre 5 : convenir des formats d'affichage des tendances et de SWOT.
- Accord du groupe nécessaire avant toute modification de `src/common/models.py`
  ou `src/pipeline.py` ; ces fichiers n'ont pas été modifiés ici.
- Aucune exécution avec le véritable serveur Ollama n'est garantie par les tests simulés.
- Les besoins I7-I11 et le branchement final à la page ne sont pas couverts par cette PR.

## Captures utiles pour la soutenance

1. Fonctions `complete_weekly_trends` et `weekly_trend_changes`.
2. Résultat de `python -m pytest` dans VS Code.
3. Exemple de SWOT avec identifiants et URLs des preuves (Ollama réellement démarré).
4. Pull Request validée et intégration testée dans le projet commun.
