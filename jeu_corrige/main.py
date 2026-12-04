import os
import sqlite3

from affichage import Affichage
from game_classes import Game, Player, Vague
from vues import OPTIONS_ECRAN_TITRE, vue_ecran_titre


def main():
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "db.db")
    db = sqlite3.connect(db_path)
    db.row_factory = sqlite3.Row 
    game = Game(Player("Joueur", 0, [], []), db, Vague(1, [], db))

    try:
        while True:
            choix = Affichage.display_vue(
                vue_ecran_titre(), len(OPTIONS_ECRAN_TITRE))
            quitter = False
            if choix == 0:
                quitter = game.launch_game()
            elif choix == 1:
                quitter = game.load_game()
            elif choix == 2:
                game.show_leaderboard()
            elif choix == 3 or choix is None:
                quitter = True
            if quitter:
                game.exit()
    finally:
        db.close()


if __name__ == "__main__":
    main()
