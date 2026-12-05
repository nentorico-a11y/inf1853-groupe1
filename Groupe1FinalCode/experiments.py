"""Campagne expérimentale, exports, graphiques et contrôle des résultats (Jean Désiré).

Sans traces : un échauffement puis cinq mesures par carte et configuration.
"""
import argparse
import hashlib
import json
import platform
from datetime import datetime, timezone
from itertools import product
from pathlib import Path
from math import nan
from statistics import median
import matplotlib
import numpy as np
import pandas as pd
from checks import verifier_chemin
from maze import generate
from search import ALGORITHMS, OPTIMALES

ROOT = Path(__file__).resolve().parent

# Protocole officiel (cahier des charges, section 8)
SIZES = [11, 21, 41, 81]
RATES = [0.0, 0.10, 0.20]
SEEDS = list(range(30))
REPETITIONS = 5
WARMUPS = 1


def run_benchmark(sizes=SIZES, rates=RATES, seeds=SEEDS,
                  output_csv=ROOT / "results/resultats.csv", progress=False):
    """Écrit résultats, cinq temps bruts, cartes, synthèse et environnement.

    Le chronomètre interne inclut la reconstruction, exclut génération,
    validation, écriture et affichage. Une carte sans solution est enregistrée
    (trouve = False, longueur et ratio vides) ; un désaccord avec BFS arrête la campagne.
    """
    sizes, rates, seeds = list(sizes), list(rates), list(seeds)
    if not sizes or not rates or not seeds:
        raise ValueError("Tailles, taux et graines non vides requis")
    out = Path(output_csv)
    out.parent.mkdir(parents=True, exist_ok=True)
    records, raw, manifest = [], [], []
    total = len(sizes) * len(rates) * len(seeds)
    for index, (n, extra, seed) in enumerate(product(sizes, rates, seeds), 1):
        maze = generate(n, extra, seed)
        # Le format TXT ne représente pas le cas départ = arrivée.
        entry = dict(taille=int(n), extra=float(extra), graine=int(seed))
        if maze.start != maze.goal:
            text = maze.to_text().encode("utf-8")
            relative = Path("cartes") / f"n{n}_extra{extra}_seed{seed}.txt"
            target = out.parent / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(text)
            entry.update(fichier=relative.as_posix(), sha256=hashlib.sha256(text).hexdigest())
        else:
            entry.update(fichier="", sha256="")
        manifest.append(entry)
        results = {}
        names = list(ALGORITHMS)
        # Répartir la position des méthodes dans l'ordre d'exécution.
        shift = (index - 1) % len(names)
        for name in names[shift:] + names[:shift]:
            search = ALGORITHMS[name]
            for _ in range(WARMUPS):
                search(maze, trace=False)
            samples, signature = [], None
            for repetition in range(1, REPETITIONS + 1):
                result = search(maze, trace=False)
                if result.explored is not None or (
                        result.path is not None and not verifier_chemin(maze, result.path)):
                    raise RuntimeError(f"Chemin invalide ou traces actives : {n}, {extra}, {seed}, {name}")
                current = (result.path, result.nodes_expanded, result.max_frontier_entries)
                if signature is not None and signature != current:
                    raise RuntimeError("Résultats non déterministes entre répétitions")
                signature = current
                samples.append(result.time_ms)
                raw.append(dict(taille=int(n), extra=float(extra), graine=int(seed),
                                methode=name, repetition=repetition, temps_ms=result.time_ms))
            results[name] = (result, median(samples))
        bfs_path = results["BFS"][0].path
        optimum = len(bfs_path) - 1 if bfs_path is not None else None
        for name in ALGORITHMS:
            result, elapsed = results[name]
            found = result.path is not None
            if found != (bfs_path is not None):
                raise RuntimeError(f"Désaccord avec BFS sur l'existence d'une solution : "
                                   f"{n}, {extra}, {seed}, {name}")
            length = len(result.path) - 1 if found else nan
            if found and (length < optimum or (name in OPTIMALES and length != optimum)):
                raise RuntimeError("Optimalité incohérente avec BFS")
            records.append(dict(taille=int(n), extra=float(extra), graine=int(seed),
                                methode=name, trouve=found, longueur=length,
                                ratio_optimalite=(length / optimum if optimum else 1.0) if found else nan,
                                etats_developpes=result.nodes_expanded,
                                frontiere_max=result.max_frontier_entries, temps_ms=elapsed))
        if progress and (index % 30 == 0 or index == total):
            print(f"{index}/{total} labyrinthes terminés", flush=True)
    df = pd.DataFrame(records)
    write_outputs(df, raw, manifest, out, sizes, rates, seeds)
    return df


def rejouer(index, csv_path=ROOT / "results/resultats.csv"):
    """F9 : recrée la carte d'une ligne du CSV et relance la même méthode.

    Renvoie (ligne, carte, résultat) ; la carte est régénérée avec (taille, extra, graine).
    """
    frame = pd.read_csv(csv_path)
    if not 0 <= index < len(frame):
        raise IndexError("Numéro de ligne hors limites")
    row = frame.iloc[index]
    maze = generate(int(row.taille), float(row.extra), int(row.graine))
    result = ALGORITHMS[row.methode](maze, trace=False)
    found = result.path is not None
    length = len(result.path) - 1 if found else nan
    optimum_path = ALGORITHMS["BFS"](maze, trace=False).path
    optimum = len(optimum_path) - 1 if optimum_path is not None else None
    ratio = (length / optimum if optimum else 1.0) if found else nan
    if (found != bool(row.trouve) or found != (optimum_path is not None)
            or (found and not verifier_chemin(maze, result.path))
            or not np.isclose(length, row.longueur, equal_nan=True)
            or not np.isclose(ratio, row.ratio_optimalite, equal_nan=True)
            or result.nodes_expanded != row.etats_developpes
            or result.max_frontier_entries != row.frontiere_max):
        raise RuntimeError("Rejeu incohérent avec les résultats enregistrés")
    return row, maze, result


def write_outputs(df, raw, manifest, out, sizes, rates, seeds):
    """Écrit résultats, temps bruts, manifeste des cartes, synthèse et environnement."""
    df.to_csv(out, index=False)
    pd.DataFrame(raw).to_csv(out.with_name("mesures_brutes.csv"), index=False)
    pd.DataFrame(manifest).to_csv(out.with_name("manifest_cartes.csv"), index=False)
    df.assign(solution_optimale=df.ratio_optimalite.eq(1)).groupby(
        ["taille", "extra", "methode"], as_index=False).agg(
        nombre_cartes=("graine", "count"), longueur_moyenne=("longueur", "mean"),
        ratio_optimalite_moyen=("ratio_optimalite", "mean"),
        proportion_solutions_optimales=("solution_optimale", "mean"),
        etats_developpes_moyens=("etats_developpes", "mean"),
        frontiere_max_moyenne=("frontiere_max", "mean"),
        temps_ms_median=("temps_ms", "median")).to_csv(out.with_name("synthese.csv"), index=False)
    env = dict(date_utc=datetime.now(timezone.utc).isoformat(),
        python=platform.python_version(), systeme=platform.platform(),
        processeur=platform.processor(), numpy=np.__version__, pandas=pd.__version__,
        matplotlib=matplotlib.__version__, tailles=list(map(int, sizes)),
        taux=list(map(float, rates)), graines=list(map(int, seeds)),
        echauffements=WARMUPS, repetitions=REPETITIONS,
        agregation="médiane des cinq temps par carte et méthode",
        departage_astar="f puis ordre d'insertion",
        departage_glouton="h puis ordre d'insertion",
        ordre_methodes="rotation déterministe par carte")
    out.with_name("environnement.json").write_text(
        json.dumps(env, ensure_ascii=False, indent=2), encoding="utf-8")


def plot_results(df, output_dir=ROOT / "results/graphiques"):
    import matplotlib.pyplot as plt
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    metrics = {"longueur": "Longueur (moyenne)",
               "etats_developpes": "États développés (moyenne)",
               "temps_ms": "Temps (médiane des médianes, ms)",
               "ratio_optimalite": "Ratio d’optimalité (moyenne)",
               "frontiere_max": "Frontière maximale (moyenne)"}
    rates = sorted(df.extra.unique())
    for col, label in metrics.items():
        fig, axes = plt.subplots(1, len(rates), figsize=(5 * len(rates), 4), squeeze=False)
        for ax, rate in zip(axes[0], rates):
            for name in ALGORITHMS:
                sub = df[(df.extra == rate) & (df.methode == name)]
                group = sub.groupby("taille")[col]
                values = group.median() if col == "temps_ms" else group.mean()
                ax.plot(values.index, values, marker="o", label=name)
            ax.set(title=f"Passages ajoutés : {rate:.0%}", xlabel="Taille", ylabel=label)
            ax.grid(alpha=.3)
        axes[0, -1].legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(out / f"{col}.png", dpi=160)
        plt.close(fig)


def validate(directory):
    from validate_results import validate as check
    return check(directory)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results")
    parser.add_argument("--valider", action="store_true", help="Contrôler une campagne existante.")
    args = parser.parse_args()
    if args.valider:
        validate(args.output_dir)
        raise SystemExit
    frame = run_benchmark(output_csv=args.output_dir / "resultats.csv", progress=True)
    plot_results(frame, args.output_dir / "graphiques")
    print(f"{len(frame)} lignes agrégées ; {len(frame) * REPETITIONS} mesures chronométrées")
