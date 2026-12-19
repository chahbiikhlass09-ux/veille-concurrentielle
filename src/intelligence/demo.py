"""Démonstration autonome de la couche Intelligence, sans services externes.

Commande : python -m src.intelligence.demo
Option : python -m src.intelligence.demo --llm (Ollama local nécessaire)
"""
import argparse
import json
from pathlib import Path

from src.intelligence.competitors import (
    compare_competitors, llm_swot_from_bundles, rule_based_swot,
)
from src.pipeline import ROOT, run_pipeline


def demo(*, use_llm: bool = False) -> dict:
    """Exécute le pipeline sur le jeu de démonstration puis analyse ses résultats."""
    sample = ROOT / "data" / "samples" / "sample_raw.json"
    bundles = run_pipeline(sample, dry_run=True)
    comparison = compare_competitors(bundles)
    analyses = {}
    for item in comparison["competitors"]:
        competitor = item["competitor"]
        analyses[competitor] = {"rules": rule_based_swot(competitor, bundles)}
        if use_llm:
            try:
                analyses[competitor]["llm"] = llm_swot_from_bundles(competitor, bundles)
            except (ValueError, OSError) as exc:
                analyses[competitor]["llm_error"] = str(exc)
    result = {"comparison": comparison, "swot": analyses}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Démonstration Intelligence, membre 4")
    parser.add_argument("--llm", action="store_true", help="Active Ollama local")
    demo(use_llm=parser.parse_args().llm)
