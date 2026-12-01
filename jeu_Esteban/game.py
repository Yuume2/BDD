class game:
    def __init__(self, name):
        self.name = name
        self.players = []
        self.vague = []
    
    def player(self, player):
        self.players.append(player)

    def saved_game(self):
        return {
            "name": self.name,
            "players": [player.__repr__() for player in self.players],
            "vague": [wave.__repr__() for wave in self.vague]
        }

    def load_game(self, saved_data):
        self.name = saved_data["name"]
        self.players = [player.na(**data) for data in saved_data["players"]]
        self.vague = list(saved_data["vague"])

    def launch_game(self):
        for player in self.players:
            print(f"Player {player.name} has joined the game.")
        for wave in self.vague:
            print(f"Wave {wave.vague} with enemies: {[enemy.name for enemy in wave.enemies]} is starting.")
