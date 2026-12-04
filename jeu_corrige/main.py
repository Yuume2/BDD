import os

from pymongo import MongoClient

from affichage import Affichage
from game_classes import Game, Player, Vague
from vues import OPTIONS_ECRAN_TITRE, vue_ecran_titre


def main():
    client = MongoClient(os.getenv("MONGO_URL"))
    db = client["game_db"]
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
        client.close()


if __name__ == "__main__":
    main()
