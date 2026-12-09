"""Affichage statique, animation et interface (Richard).

Couleurs : mur noir, libre blanc, départ vert, arrivée rouge,
case développée bleu clair, chemin final orange.
"""
from __future__ import annotations
from pathlib import Path
import random
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from matplotlib.widgets import Button, CheckButtons, RadioButtons, Slider, TextBox
from maze import Maze, generate
from search import SearchResult

# Valeurs tirées en mode automatique : celles de la campagne officielle.
TAILLES_AUTO = (11, 21, 41, 81)
TAUX_AUTO = (0.0, 0.1, 0.2)
GRAINE_MAX = 9999


COLOR_MAP = ListedColormap([
    "#FFFFFF",  # 0 : Case libre (Blanc)
    "#000000",  # 1 : Mur (Noir)
    "#87CEFA",  # 2 : Case développée (Bleu clair)
    "#FFA500",  # 3 : Chemin final (Orange)
    "#2E8B57",  # 4 : Départ (Vert)
    "#DC143C",  # 5 : Arrivée (Rouge)
])


def _build_base_canvas(maze: Maze) -> np.ndarray:
    canvas = maze.grid.astype(int).copy()
    canvas[maze.start] = 4
    canvas[maze.goal] = 5
    return canvas


def _add_legend(ax: plt.Axes) -> None:
    labels = ["Case libre", "Mur", "Case développée", "Chemin final",
              "Départ (clic gauche)", "Arrivée (clic droit)"]
    legend_elements = [Patch(facecolor=color, edgecolor="gray", label=label)
                       for color, label in zip(COLOR_MAP.colors, labels)]
    ax.legend(
        handles=legend_elements,
        loc="upper left",
        bbox_to_anchor=(1.02, 1.0),
        borderaxespad=0.0,
        frameon=True,
        fontsize=8.5,
    )


def _format_grid_axes(ax: plt.Axes, maze: Maze, title: str) -> None:
    rows, cols = maze.shape
    ax.set_title(title, fontsize=11, fontweight="bold", pad=10)
    if rows <= 25 and cols <= 25:
        ax.set_xticks(np.arange(cols))
        ax.set_yticks(np.arange(rows))
        ax.set_xticks(np.arange(-0.5, cols, 1), minor=True)
        ax.set_yticks(np.arange(-0.5, rows, 1), minor=True)
        ax.grid(which="minor", color="#CCCCCC", linestyle="-", linewidth=0.6)
        ax.tick_params(which="minor", bottom=False, left=False)
    else:
        ax.set_xticks([])
        ax.set_yticks([])
    ax.set_xlabel("Colonne")
    ax.set_ylabel("Ligne")


def _metrics(result):
    status = ("Aucun chemin trouvé" if result.path is None
              else f"Longueur : {len(result.path) - 1}")
    return (f"{status}  |  États développés : {result.nodes_expanded}  |  "
            f"Temps : {result.time_ms:.3f} ms")


def show_static(maze: Maze, result: SearchResult | None = None, title: str = "Labyrinthe") -> None:
    """Affichage statique de la grille seule ou avec le résultat complet d'une recherche."""
    canvas = _build_base_canvas(maze)

    if result is not None:
        for cells, color in ((result.explored, 2), (result.path, 3)):
            for cell in cells or []:
                if cell not in (maze.start, maze.goal):
                    canvas[cell] = color

    fig, ax = plt.subplots(figsize=(7.5, 5.2))
    plt.subplots_adjust(right=0.72, bottom=0.18)

    ax.imshow(canvas, cmap=COLOR_MAP, vmin=0, vmax=5, origin="upper")
    _format_grid_axes(ax, maze, title)
    _add_legend(ax)

    if result is not None:
        info = _metrics(result)
        fig.text(0.05, 0.04, info, fontsize=10, fontweight="bold")

    plt.show()


def afficher(maze, result=None, titre="Labyrinthe"):
    """Nom prévu par le contrat : affichage statique (F7)."""
    show_static(maze, result, titre)


# ---------- Animation (F10) : exploration, puis déplacement sur le chemin final

def update_frame(self):
    if not self.is_running:
        return (self.im, self.agent_marker)

    n_exp = len(self.explored_steps)
    n_path = len(self.path_steps)

    if self.current_frame < n_exp:
        cell = self.explored_steps[self.current_frame]
        if cell != self.maze.start and cell != self.maze.goal:
            self.canvas[cell] = 2
        self.im.set_data(self.canvas)
        self.phase_text.set_text(
            f"Phase 1/2 — Exploration ({self.current_frame + 1}/{n_exp}) : ordre interne de l'algorithme"
        )
        self.current_frame += 1

    elif self.current_frame < n_exp + n_path:
        path_idx = self.current_frame - n_exp
        if path_idx == 0:
            for step in self.path_steps[1:-1]:
                self.canvas[step] = 3
        cell = self.path_steps[path_idx]
        if cell != self.maze.start and cell != self.maze.goal:
            self.canvas[cell] = 3
        self.im.set_data(self.canvas)
        self.agent_marker.set_data([cell[1]], [cell[0]])
        self.phase_text.set_text(
            f"Phase 2/2 — Chemin final ({path_idx}/{max(0, n_path - 1)}) : déplacement continu"
        )
        self.current_frame += 1

    else:
        self.is_running = False
        if self.result is None or self.result.path is None:
            self.phase_text.set_text("Terminé : Aucun chemin trouvé")
        else:
            self.phase_text.set_text(f"Terminé : Chemin trouvé ({len(self.result.path) - 1} déplacements)")

    return (self.im, self.agent_marker)


# ---------- Interface interactive (F11)

class MazeVisualizer:
    LOGO_PATH = Path(__file__).resolve().parent / "data/logo.png"

    def __init__(self, maze, algorithms, default_algo="BFS", save_path=None):
        self.save_path = Path(save_path) if save_path else Path(__file__).resolve().parent / "data/carte_personnalisee.txt"
        self.maze, self.algorithms = maze, algorithms
        self.current_algo = default_algo if default_algo in algorithms else next(iter(algorithms))
        self.fig, self.ax = plt.subplots(figsize=(10, 7))
        self.fig.subplots_adjust(left=.08, right=.64, top=.88, bottom=.25)
        self.canvas = _build_base_canvas(maze)
        self.im = self.ax.imshow(self.canvas, cmap=COLOR_MAP, vmin=0, vmax=5)
        _format_grid_axes(self.ax, maze, "Navigation")
        _add_legend(self.ax)
        self.agent_marker, = self.ax.plot([], [], "o", color="#1E3A8A", markeredgecolor="white")
        self.phase_text = self.fig.text(.08, .93, "Prêt")
        self.coords_text = self.fig.text(.08, .17, "")
        self.metrics_text = self.fig.text(.08, .12, "")
        self.radio = RadioButtons(self.fig.add_axes([.69,.40,.28,.22]), list(algorithms),
                                  active=list(algorithms).index(self.current_algo))
        self.radio.on_clicked(self.change_algorithm)
        self.buttons = []
        for x, y, w, label, action in [(.08,.04,.13,"Lancer",self.start),
                (.23,.04,.13,"Pause",self.pause), (.38,.04,.17,"Réinitialiser",self.reset),
                (.69,.04,.13,"Enregistrer TXT",self.save)]:
            button = Button(self.fig.add_axes([x,y,w,.055]), label)
            button.on_clicked(action)
            self.buttons.append(button)
        self.speed = Slider(self.fig.add_axes([.72,.30,.20,.04]), "Délai (ms)", 10, 500, valinit=160)
        self.speed.on_changed(self.change_speed)
        # Génération d'un nouveau labyrinthe depuis l'interface (taille, taux, graine)
        rows, cols = maze.shape
        taille_init = str(rows) if rows == cols else "21"
        self.gen_button = Button(self.fig.add_axes([.84,.04,.13,.055]), "Générer")
        self.gen_button.on_clicked(self.generate_new)
        self.size_box = TextBox(self.fig.add_axes([.725,.13,.05,.045]), "Taille ", initial=taille_init)
        self.rate_box = TextBox(self.fig.add_axes([.83,.13,.05,.045]), "Taux ", initial="0.1")
        self.seed_box = TextBox(self.fig.add_axes([.935,.13,.045,.045]), "Graine ", initial="0")
        # Mode de génération : automatique (tirage) ou manuel (valeurs saisies)
        self.mode_radio = RadioButtons(self.fig.add_axes([.69,.19,.14,.085]), ["Automatique", "Manuel"], active=1)
        self.mode_radio.on_clicked(self.change_mode)
        self.auto_check = CheckButtons(self.fig.add_axes([.84,.19,.13,.085]), ["Lancer\naussitôt"], [True])
        self.rng = random.Random()
        self._add_logo()
        self.mode = "Manuel"
        self._set_boxes_active(True)
        self.fig.canvas.mpl_connect("button_press_event", self.click)
        self.compute()
        self.anim = FuncAnimation(self.fig, lambda frame: update_frame(self), interval=160,
                                  cache_frame_data=False)

    def _redraw_grid(self):
        """Redessine la grille quand la carte change de dimensions."""
        self.ax.clear()
        self.canvas = _build_base_canvas(self.maze)
        self.im = self.ax.imshow(self.canvas, cmap=COLOR_MAP, vmin=0, vmax=5)
        _format_grid_axes(self.ax, self.maze, "Navigation")
        _add_legend(self.ax)
        self.agent_marker, = self.ax.plot([], [], "o", color="#1E3A8A", markeredgecolor="white")

    def _add_logo(self):
        """Affiche data/logo.png en haut à droite et comme icône de fenêtre, s'il existe."""
        path = Path(self.LOGO_PATH)
        if not path.exists():
            return
        try:
            image = plt.imread(path)
        except (OSError, ValueError, SyntaxError):
            return
        self.logo_ax = self.fig.add_axes([.86,.80,.12,.17])
        self.logo_ax.imshow(image)
        self.logo_ax.axis("off")
        manager = getattr(self.fig.canvas, "manager", None)
        window = getattr(manager, "window", None)
        try:
            manager.set_window_title("Navigation dans des labyrinthes — Groupe 1")
        except Exception:
            pass
        try:  # Windows : icône propre dans la barre des tâches (sinon celle de Python)
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Groupe1.Labyrinthes")
        except Exception:
            pass
        try:
            if hasattr(window, "setWindowIcon"):  # moteur Qt (QtAgg)
                from matplotlib.backends.qt_compat import QtGui
                self._icon = QtGui.QIcon(str(path))
                window.setWindowIcon(self._icon)
            elif hasattr(window, "iconphoto"):  # moteur Tk (TkAgg)
                import tkinter as tk
                self._icon = tk.PhotoImage(file=str(path), master=window)
                window.iconphoto(True, self._icon)
        except Exception:
            pass

    def _set_boxes_active(self, active):
        """Rend les champs modifiables (manuel) ou grisés (automatique)."""
        for box in (self.size_box, self.rate_box, self.seed_box):
            box.set_active(active)
            box.color = "white" if active else "#E5E7EB"
            box.hovercolor = "#F3F4F6" if active else "#E5E7EB"
            box.ax.set_facecolor(box.color)
            box.text_disp.set_color("black" if active else "#6B7280")
        self.fig.canvas.draw_idle()

    def change_mode(self, label):
        self.mode = label
        self._set_boxes_active(label == "Manuel")
        if label == "Automatique":
            self.phase_text.set_text("Mode automatique : cliquez sur Générer pour tirer une carte")
        else:
            self.phase_text.set_text("Mode manuel : saisissez Taille, Taux et Graine, puis Générer")
        self.fig.canvas.draw_idle()

    def _tirer_parametres(self):
        """Tire une taille, un taux et une graine, et les affiche dans les champs."""
        self.size_box.set_val(str(self.rng.choice(TAILLES_AUTO)))
        self.rate_box.set_val(str(self.rng.choice(TAUX_AUTO)))
        self.seed_box.set_val(str(self.rng.randint(0, GRAINE_MAX)))

    def generate_new(self, event=None):
        """Génère une carte : tirée au hasard (automatique) ou saisie (manuel)."""
        if self.mode == "Automatique":
            self._tirer_parametres()
        try:
            n = int(self.size_box.text)
            rate = float(self.rate_box.text.replace(",", "."))
            seed = int(self.seed_box.text)
            maze = generate(n, extra=rate, seed=seed)
        except ValueError as err:
            self.phase_text.set_text(f"Paramètres invalides : {err} (taille impaire >= 5, taux entre 0 et 1)")
            self.fig.canvas.draw_idle()
            return
        self.maze = maze
        self._redraw_grid()
        self.compute()
        info = f"Carte {n} × {n}, taux {rate:.2f}, graine {seed}"
        if self.mode == "Automatique" and self.auto_check.get_status()[0]:
            self.start()
            self.phase_text.set_text(f"{info} — recherche en cours")
        else:
            self.phase_text.set_text(f"{info} — cliquez sur Lancer")
        self.fig.canvas.draw_idle()

    def compute(self):
        self.result = self.algorithms[self.current_algo](self.maze, trace=True)
        self.explored_steps = self.result.explored or []
        self.path_steps = self.result.path or []
        self.total_frames = len(self.explored_steps) + len(self.path_steps)
        self.metrics_text.set_text(_metrics(self.result))
        self.coords_text.set_text(f"Départ : {self.maze.start} | Arrivée : {self.maze.goal}")
        self.reset()

    def reset(self, event=None):
        self.is_running = False
        self.current_frame = 0
        self.canvas = _build_base_canvas(self.maze)
        self.im.set_data(self.canvas)
        self.agent_marker.set_data([], [])
        self.ax.set_title(f"Navigation — {self.current_algo}")
        self.phase_text.set_text("Prêt — cliquez sur Lancer")
        self.fig.canvas.draw_idle()

    def start(self, event=None):
        if self.current_frame >= self.total_frames:
            self.reset()
        self.is_running = True
        self.phase_text.set_text("Recherche — animation en cours")
        self.fig.canvas.draw_idle()

    def pause(self, event=None):
        self.is_running = False
        self.phase_text.set_text("En pause")
        self.fig.canvas.draw_idle()

    def change_algorithm(self, label):
        self.current_algo = label
        self.compute()

    def change_speed(self, value):
        self.anim._interval = int(value)
        self.anim.event_source.interval = int(value)

    def click(self, event):
        if event.inaxes != self.ax or event.xdata is None or event.ydata is None:
            return
        cell = (round(event.ydata), round(event.xdata))
        if not self.maze.is_free(cell) or event.button not in (1, 3):
            return
        setter = self.maze.set_start if event.button == 1 else self.maze.set_goal
        setter(cell)
        self.compute()

    def save(self, event=None):
        if self.maze.start == self.maze.goal:
            self.phase_text.set_text("TXT : départ et arrivée doivent être distincts")
            self.fig.canvas.draw_idle()
            return
        self.maze.save(self.save_path)
        self.phase_text.set_text("Carte enregistrée")
        self.fig.canvas.draw_idle()

    def show(self):
        plt.show()
