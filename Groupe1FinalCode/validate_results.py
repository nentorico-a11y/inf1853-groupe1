"""Validation indépendante des fichiers de la campagne officielle."""
import argparse
import hashlib
from itertools import product
from pathlib import Path
import numpy as np
import pandas as pd
from maze import generate
from search import ALGORITHMS, OPTIMALES
from experiments import SIZES, RATES, SEEDS, REPETITIONS

def validate(directory):
    directory = Path(directory)
    df = pd.read_csv(directory / "resultats.csv")
    raw = pd.read_csv(directory / "mesures_brutes.csv")
    manifest = pd.read_csv(directory / "manifest_cartes.csv")
    keys = ["taille", "extra", "graine", "methode"]
    n_cartes = len(SIZES) * len(RATES) * len(SEEDS)
    n_resultats = n_cartes * len(ALGORITHMS)
    assert len(manifest) == n_cartes and len(df) == n_resultats
    assert len(raw) == n_resultats * REPETITIONS
    assert not df.duplicated(keys).any()
    assert not manifest.duplicated(keys[:3]).any()
    assert set(df.taille) == set(SIZES) and set(df.extra) == set(RATES)
    assert set(df.graine) == set(SEEDS) and set(df.methode) == set(ALGORITHMS)
    assert df.trouve.all() and df.temps_ms.ge(0).all() and raw.temps_ms.ge(0).all()
    assert not raw.duplicated(keys + ["repetition"]).any()
    counts = raw.groupby(keys).size()
    assert counts.eq(REPETITIONS).all()
    assert set(raw.repetition) == set(range(1, REPETITIONS + 1))
    medians = raw.groupby(keys).temps_ms.median().sort_index()
    actual = df.set_index(keys).temps_ms.sort_index()
    assert medians.index.equals(actual.index)
    assert np.allclose(medians, actual, rtol=1e-12, atol=1e-12)
    lengths = df.pivot(index=keys[:3], columns="methode", values="longueur")
    for name in ALGORITHMS:
        assert (lengths[name] >= lengths.BFS).all()
        if name in OPTIMALES:
            assert lengths[name].equals(lengths.BFS)
    expected = set(product(SIZES, RATES, SEEDS))
    assert set(manifest[keys[:3]].itertuples(index=False, name=None)) == expected
    assert set(df[keys].itertuples(index=False, name=None)) == {(*k, m) for k in expected for m in ALGORITHMS}
    assert np.isfinite(df.temps_ms).all() and np.isfinite(raw.temps_ms).all()
    assert df.etats_developpes.ge(0).all() and df.frontiere_max.ge(1).all()
    optimum = df.merge(df[df.methode == "BFS"][keys[:3] + ["longueur"]], on=keys[:3], suffixes=("", "_bfs"))
    assert np.allclose(optimum.ratio_optimalite, optimum.longueur / optimum.longueur_bfs)
    for row in manifest.itertuples(index=False):
        texte = generate(row.taille, row.extra, row.graine).to_text().encode("utf-8")
        saved = (directory / row.fichier).read_bytes()
        assert saved == texte
        assert hashlib.sha256(saved).hexdigest() == row.sha256
    for n in SIZES:
        for seed in SEEDS:
            a, b, c = [generate(n, extra, seed).grid for extra in RATES]
            assert np.all(b <= a) and np.all(c <= b)
    print(f"Validation réussie : {n_cartes} cartes, {n_resultats} résultats, "
          f"{n_resultats * REPETITIONS} temps et {len(SIZES) * len(SEEDS)} triplets emboîtés.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=Path(__file__).resolve().parent / "results")
    validate(parser.parse_args().directory)
