import copy
import random
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from affichage import Affichage
from vues import (OPTIONS_TOUR, vue_charger_sauvegarde, vue_choix_cible, vue_game_over, vue_info_tour,
                  vue_inventaire, vue_leaderboard, vue_quitter, vue_selection_cible_objet,
                  vue_selection_equipe, vue_tour_joueur)
from model import (CharacterDB, CharacterSaveDB, Difficulty, MonsterDB, MonsterSaveDB,
                   SaveDB, ScoreDB, VagueDB)

ACTION_ATTAQUER, ACTION_OBJET, ACTION_PASSER, ACTION_SAUVEGARDER = range(4)


@dataclass
class Item:
    name: str

    item_type: str
    # Probabilité entre 0 et 1, comme dans la collection "rarities"
    drop_rate: float
    rarity: str
    stats: Dict[str, int] = field(default_factory=dict)
    description: str = ""

    def __str__(self) -> str:
        return self.name


@dataclass
class Equipable(Item):
    pass


@dataclass
class Consumable(Item):
    def use(self, target: "Entity"):
        for stat, value in self.stats.items():
            if stat == "hp":
                target.heal(value)
            elif stat == "attack":
                target.attack += value
            elif stat == "defense":
                target.defense += value
            else:
                raise ValueError(f"Statistique inconnue : {stat}")


class Entity(ABC):
    def __init__(self, name: str, hp: int, max_hp: int, attack: int, defense: int):
        self.name = name
        self.hp = hp
        self.max_hp = max_hp
        self.attack = attack
        self.defense = defense

    def is_alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, amount: int):
        self.hp = max(0, self.hp - amount)

    def heal(self, amount: int):
        self.hp = min(self.max_hp, self.hp + amount)

    def attack_target(self, target: "Entity") -> int:
        damage = self._compute_damage(target)
        target.take_damage(damage)
        return damage

    @abstractmethod
    def play_turn(self, player: "Player", ennemies: List["Enemy"]):
        ...

    def _compute_damage(self, target: "Entity") -> int:
        damage = max(1, self.attack - target.defense)
        return damage

    def __str__(self) -> str:
        if not self.is_alive():
            return f"{self.name} KO"
        return f"{self.name} PV {self.hp}/{self.max_hp} ATK {self.attack} DEF {self.defense}"


class Enemy(Entity):
    def __init__(self, name: str, hp: int, max_hp: int, attack: int, defense: int,
                 dropables: Optional[List[Item]] = None):
        super().__init__(name, hp, max_hp, attack, defense)
        self.dropables: List[Item] = list(dropables or [])

    def is_dropped(self, item: Item) -> bool:
        drop_rate = int(item.drop_rate * 100)
        if random.randint(1, 100) <= drop_rate:
            return True
        return False

    def drop_loot(self) -> List[Item]:
        loot: List[Item] = []
        for item in self.dropables:
            if self.is_dropped(item):
                loot.append(item)
        return loot

    def play_turn(self, player: "Player", ennemies: List["Enemy"]):
        # Pour un monstre, "ennemies" est la liste des monstres de la vague (affichage)
        target = self._choose_target(player.team)
        if target is None:
            return

        damage = self.attack_target(target)
        message = f"{self.name} inflige {damage} points de dégâts à {target.name}"
        if not target.is_alive():
            message += f"\n{target.name} est KO !"
        Affichage.display_vue(vue_info_tour(player.team, message, ennemies))

    def _choose_target(self, team: List["Character"]) -> "Character | None":
        alive_characters = [char for char in team if char.is_alive()]
        if not alive_characters:
            return None
        return random.choice(alive_characters)

    def __str__(self) -> str:
        if not self.is_alive():
            return f"{self.name} KO"
        return f"{self.name} PV {self.hp}/{self.max_hp} ATK {self.attack} DEF {self.defense} \n Loot: {[item.name for item in self.dropables]}"


class Character(Entity):
    def __init__(self, name: str, hp: int, max_hp: int, attack: int, defense: int,
                 equipement: Optional[List[Equipable]] = None):
        self.equipement: List[Equipable] = []
        self._base_attack = attack
        self._base_defense = defense
        super().__init__(name, hp, max_hp, attack, defense)
        for item in equipement or []:
            self.equip_item(item)

    # attack et defense sont dérivées : valeur de base + bonus de l'équipement.
    # Le setter retire le bonus pour que "perso.attack += 10" ne modifie que la base.
    @property
    def attack(self) -> int:
        return self._base_attack + self._equipment_bonus("attack")

    @attack.setter
    def attack(self, value: int):
        self._base_attack = value

    @property
    def defense(self) -> int:
        return self._base_defense + self._equipment_bonus("defense")

    @defense.setter
    def defense(self, value: int):
        self._base_defense = value

    def equip_item(self, item: Equipable) -> Equipable | None:
        removed_item: Equipable | None = None
        if not self.is_slot_available(item.item_type):
            equipped_item = self.get_equipment(item.item_type)
            if equipped_item is None:
                raise ValueError(
                    f"{self.name} a déjà un équipement de type {item.item_type} mais aucun objet n'a été trouvé pour le déséquiper")
            removed_item = self.unequip_item(equipped_item)
        self.equipement.append(item)
        return removed_item

    def unequip_item(self, item: Equipable) -> Equipable:
        self.equipement.remove(item)
        return item

    def is_slot_available(self, slot_name: str) -> bool:
        return self.get_equipment(slot_name) is None

    def get_equipment(self, slot_name: str) -> Optional[Equipable]:
        for item in self.equipement:
            if item.item_type == slot_name:
                return item
        return None

    def project_damage(self, target: Entity) -> int:
        return self._compute_damage(target)

    def play_turn(self, player: "Player", ennemies: List["Enemy"]) -> bool:
        """Retourne False si le joueur annule (Échap) le choix de la cible."""
        action = Affichage.display_vue(vue_choix_cible(
            player.team, self, ennemies), len(ennemies))
        if action is None:
            return False
        target = ennemies[action]
        damage = self.attack_target(target)
        Affichage.display_vue(vue_info_tour(
            player.team, f"{self.name} inflige {damage} points de dégâts à {target.name}", ennemies))
        if not target.is_alive():
            list_of_loot = target.drop_loot()
            player.inventory.extend(list_of_loot)
            message = f"{target.name} est vaincu !"
            if list_of_loot:
                message += f"\n{self.name} récupère : {', '.join(item.name for item in list_of_loot)}"
            Affichage.display_vue(vue_info_tour(player.team, message, ennemies))
        return True

    def _equipment_bonus(self, stat: str) -> int:
        return sum(item.stats.get(stat, 0) for item in self.equipement)

    @classmethod
    def from_dto(cls, data: CharacterDB) -> "Character":
        return cls(
            name=data.name,
            hp=data.hp,
            max_hp=data.hp,
            attack=data.attack,
            defense=data.defense,
            equipement=[]
        )

    @classmethod
    def from_save(cls, db, data: CharacterSaveDB) -> "Character":
        base = CharacterDB.find_by_name(db, data.name)
        if base is None:
            raise ValueError(f"Personnage inconnu : {data.name}")
        character = cls.from_dto(base)
        character.hp = max(0, min(data.hp, character.max_hp))
        for item in data.equipement:
            character.equip_item(item.to_game_item(db))
        return character

    def to_save(self) -> CharacterSaveDB:
        return CharacterSaveDB(name=self.name, hp=self.hp, equipement=list(self.equipement))


class Player:
    def __init__(self, name: str, score: int, team: List[Character], inventory: List[Item]):
        self.name = name
        self.score = score
        self.team = team
        self.inventory = inventory

    def _is_team_full(self) -> bool:
        # Assuming the team is full when it has 3 characters
        return len(self.team) >= 3

    def _get_available_characters(self, db) -> List[Character]:
        result = CharacterDB.find_all(db)

        return [Character.from_dto(data) for data in result]

    def get_alive_characters(self) -> List[Character]:
        return [char for char in self.team if char.is_alive()]

    def create_team(self, db):
        available_characters = self._get_available_characters(db)
        while not self._is_team_full() and available_characters:
            to_add = self.pick_character(available_characters)
            if to_add is None:
                continue
            self.team.append(to_add)
            available_characters.remove(to_add)

    def pick_character(self, available_characters: List[Character]) -> Optional[Character]:
        index_of_selection = Affichage.display_vue(
            vue_selection_equipe(self.team, available_characters), len(available_characters))
        if index_of_selection is None:
            return None
        return available_characters[index_of_selection]

    def is_team_alive(self) -> bool:
        return any(char.is_alive() for char in self.team)

    def check_inventory(self) -> bool:
        """Retourne True si un objet a été utilisé."""
        index_of_selection = Affichage.display_vue(
            vue_inventaire(self.inventory, self.team), len(self.inventory))
        if index_of_selection is None or len(self.inventory) == 0:
            return False
        selected_item = self.inventory[index_of_selection]
        return self.use_item(selected_item)

    def use_item(self, item: Item) -> bool:
        index_of_selection = Affichage.display_vue(
            vue_selection_cible_objet(item, self.team), len(self.team))
        if index_of_selection is None:
            return False
        selected_character: Character = self.team[index_of_selection]
        if not selected_character.is_alive():
            return False
        self.inventory.remove(item)
        if isinstance(item, Equipable):
            removed_item = selected_character.equip_item(item)
            if removed_item is not None:
                self.inventory.append(removed_item)
        elif isinstance(item, Consumable):
            item.use(selected_character)
        else:
            raise ValueError(f"Item de type inconnu : {type(item)}")
        return True

    def improve_score(self, turn: int):
        multiplier = max(1, 5 - turn - 1)

        for character in self.team:
            if character.is_alive():
                self.score += character.hp * multiplier


class Vague:
    def __init__(self, vague_actuelle: int, monsters: List[Enemy], db):
        self.vague_actuelle = vague_actuelle
        self.monsters = monsters
        self.db = db
        self.save_requested = False

    def pick_enemies(self) -> None:
        vague = VagueDB.find_wave_number(self.db, self.vague_actuelle)
        lap = self.get_difficulty()
        possible_monsters = VagueDB.get_enemies(self.db, vague, lap)
        # copie : random.choices peut tirer plusieurs fois le même monstre
        self.monsters = [copy.deepcopy(monster)
                         for monster in random.choices(possible_monsters, k=3)]
        self._rename_duplicates()

    def _rename_duplicates(self) -> None:
        counts: Dict[str, int] = {}
        for monster in self.monsters:
            counts[monster.name] = counts.get(monster.name, 0) + 1
        seen: Dict[str, int] = {}
        for monster in self.monsters:
            if counts[monster.name] > 1:
                seen[monster.name] = seen.get(monster.name, 0) + 1
                monster.name = f"{monster.name} {seen[monster.name]}"

    def _is_vague_over(self, player: Player) -> bool:
        return not player.is_team_alive() or not self.get_alive_monsters()

    def play_vague(self, player: Player) -> bool:
        """Joue la vague. Retourne False si l'équipe est vaincue.

        Si le joueur demande une sauvegarde, la vague s'interrompt
        (save_requested passe à True) et retourne True.
        """
        self.save_requested = False
        # Une vague chargée depuis une sauvegarde a déjà ses monstres
        if not self.get_alive_monsters():
            self.pick_enemies()
        turn = 1
        while not self._is_vague_over(player):
            self._player_turn(player)
            if self.save_requested:
                return True
            self._monster_turn(player)
            turn += 1

        if player.is_team_alive():
            Affichage.display_vue(vue_info_tour(
                player.team, f"Vague {self.vague_actuelle} terminée !", self.monsters))
            self.vague_actuelle += 1
            player.improve_score(turn)
            self.monsters = []

        return player.is_team_alive()

    def get_alive_monsters(self) -> List[Enemy]:
        return [monster for monster in self.monsters if monster.is_alive()]

    def _monster_turn(self, player: Player):
        for monster in self.get_alive_monsters():
            if not player.is_team_alive():
                return
            monster.play_turn(player, self.monsters)

    def _player_turn(self, player: Player):
        for character in player.get_alive_characters():
            done = False
            while not done:
                alive_monsters = self.get_alive_monsters()
                if not alive_monsters:
                    return
                action = Affichage.display_vue(
                    vue_tour_joueur(player.team, character, alive_monsters), len(OPTIONS_TOUR))
                done = self.launch_process(
                    action, character, player, alive_monsters)
                if self.save_requested:
                    return

    def launch_process(self, choix, perso: Character, player: Player, monsters: List[Enemy]) -> bool:
        """Exécute l'action choisie. Retourne True si le tour du personnage est terminé."""
        if choix == ACTION_ATTAQUER:
            return perso.play_turn(player, monsters)
        if choix == ACTION_OBJET:
            return player.check_inventory()
        if choix == ACTION_PASSER:
            return True
        if choix == ACTION_SAUVEGARDER:
            self.save_requested = True
            return True
        return False

    def get_difficulty(self) -> int:
        return VagueDB.get_lap(self.db, self.vague_actuelle)

    def to_save(self) -> List[MonsterSaveDB]:
        return [MonsterSaveDB(name=mon.name, hp=mon.hp) for mon in self.get_alive_monsters()]

    @classmethod
    def from_save(cls, db, vague_actuelle: int, monsters: List[MonsterSaveDB]) -> "Vague":
        vague = cls(vague_actuelle, [], db)
        difficulty = Difficulty.get_difficulty(db, vague.get_difficulty())
        for saved in monsters:
            # le nom peut avoir été suffixé ("Goblin 2") pour les doublons
            base_name = saved.name
            dto = MonsterDB.find_by_name(db, base_name)
            if dto is None:
                base_name = saved.name.rsplit(" ", 1)[0]
                dto = MonsterDB.find_by_name(db, base_name)
            if dto is None:
                raise ValueError(f"Monstre inconnu : {saved.name}")
            enemy = dto.to_enemy(db, difficulty)
            enemy.name = saved.name
            enemy.hp = max(0, min(saved.hp, enemy.max_hp))
            vague.monsters.append(enemy)
        return vague


class Game:

    def __init__(self, player: Player, mongoclient, vague: Vague):
        self.player = player
        # base de données MongoDB (client["game_db"])
        self.mongoclient = mongoclient
        self.vague = vague

    def _ask_player_name(self) -> str:
        name = Affichage.demander_input("Entrez votre pseudo : ").strip()
        return name or "Joueur"

    def save_game(self):
        save_data = SaveDB(
            player_name=self.player.name,
            score=self.player.score,
            vague_actuelle=self.vague.vague_actuelle,
            equipe=[char.to_save() for char in self.player.team],
            monsters=self.vague.to_save(),
            inventaire=list(self.player.inventory)
        )
        save_data.save(self.mongoclient)
        Affichage.display_vue(vue_info_tour(
            self.player.team, f"Partie de {self.player.name} sauvegardée (vague {self.vague.vague_actuelle})", self.vague.monsters))

    def load_game(self) -> bool:
        """Charge une sauvegarde et la joue. Retourne True si le joueur veut quitter."""
        save_data = SaveDB.find_all(self.mongoclient)
        choix = Affichage.display_vue(
            vue_charger_sauvegarde(save_data), len(save_data))
        if choix is None or not save_data:
            return False
        save = save_data[choix]
        team = [Character.from_save(self.mongoclient, char) for char in save.equipe]
        inventory: List[Item] = [item.to_game_item(self.mongoclient)
                                 for item in save.inventaire]
        self.player = Player(save.player_name, save.score, team, inventory)
        self.vague = Vague.from_save(
            self.mongoclient, save.vague_actuelle, save.monsters)
        return self._play()

    def launch_game(self) -> bool:
        """Lance une nouvelle partie. Retourne True si le joueur veut quitter."""
        self.player = Player(self._ask_player_name(), 0, [], [])
        self.vague = Vague(1, [], self.mongoclient)
        self.player.create_team(self.mongoclient)
        return self._play()

    def _play(self) -> bool:
        while self.vague.play_vague(self.player):
            if self.vague.save_requested:
                self.save_game()
                return False
        return self.game_over()

    def game_over(self) -> bool:
        ScoreDB(player_name=self.player.name,
                score=self.player.score).save(self.mongoclient)
        # partie perdue : la sauvegarde n'a plus de sens
        SaveDB.delete(self.mongoclient, self.player.name)
        Affichage.display_vue(vue_info_tour(
            self.player.team, f"Votre équipe est vaincue à la vague {self.vague.vague_actuelle}.\nScore final : {self.player.score}", self.vague.monsters))
        choix = Affichage.display_vue(vue_game_over(), 2)
        return choix == 1

    def show_leaderboard(self):
        leaderboard_data = ScoreDB.get_leaderboard(self.mongoclient)
        Affichage.display_vue(vue_leaderboard(leaderboard_data))

    def exit(self):
        from sys import exit
        Affichage.display_vue(vue_quitter())
        exit()