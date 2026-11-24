from pathlib import Path
import argparse
from maze import generate, load
from search import ALGORITHMS
from visualize import MazeVisualizer


def main() -> None:
    parser = argparse.ArgumentParser(description="Visualisation interactive des recherches sur labyrinthe.")
    parser.add_argument("--map", type=str, default=str(Path(__file__).resolve().parent / "data/exemple.txt"), help="Chemin vers un fichier TXT de carte.")
    parser.add_argument("--size", type=int, default=None, help="Génère un labyrinthe carré impair (ex. 11, 21).")
    parser.add_argument("--rate", type=float, default=0.10, help="Taux de passages ajoutés (ex. 0.0, 0.10, 0.20).")
    parser.add_argument("--seed", type=int, default=0, help="Graine aléatoire pour la génération.")
    parser.add_argument("--start", type=int, nargs=2, default=None, metavar=("LIG", "COL"), help="Départ personnalisé.")
    parser.add_argument("--goal", type=int, nargs=2, default=None, metavar=("LIG", "COL"), help="Arrivée personnalisée.")
    parser.add_argument("--rejouer", type=int, default=None, metavar="LIGNE",
                        help="Rejoue la ligne LIGNE (0 = première) de results/resultats.csv (F9).")
    args = parser.parse_args()

    if args.rejouer is not None:
        from experiments import rejouer
        row, maze, _ = rejouer(args.rejouer)
        print(f"Ligne {args.rejouer} : taille {row.taille}, extra {row.extra}, "
              f"graine {row.graine}, méthode {row.methode}")
        MazeVisualizer(maze=maze, algorithms=ALGORITHMS, default_algo=row.methode).show()
        return

    if args.size is not None:
        maze = generate(args.size, extra=args.rate, seed=args.seed)
    else:
        maze = load(args.map)

    if args.start is not None:
        maze.set_start((args.start[0], args.start[1]))
    if args.goal is not None:
        maze.set_goal((args.goal[0], args.goal[1]))

    visualizer = MazeVisualizer(maze=maze, algorithms=ALGORITHMS, default_algo="BFS")
    visualizer.show()


if __name__ == "__main__":
    main()
