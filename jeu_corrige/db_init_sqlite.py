"""Crée et remplit la base SQLite db.db (même contenu que db_init.py pour MongoDB)."""
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "db.db")

SCHEMA = """
DROP TABLE IF EXISTS save_inventory;
DROP TABLE IF EXISTS save_monsters;
DROP TABLE IF EXISTS save_character_equipment;
DROP TABLE IF EXISTS save_characters;
DROP TABLE IF EXISTS saves;
DROP TABLE IF EXISTS scores;
DROP TABLE IF EXISTS difficulty;
DROP TABLE IF EXISTS vague_monsters;
DROP TABLE IF EXISTS vagues;
DROP TABLE IF EXISTS monster_drops;
DROP TABLE IF EXISTS monsters;
DROP TABLE IF EXISTS characters;
DROP TABLE IF EXISTS item_effects;
DROP TABLE IF EXISTS items;
DROP TABLE IF EXISTS rarities;

CREATE TABLE rarities (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name VARCHAR(50) NOT NULL UNIQUE,
  drop_rate DECIMAL(4,2) NOT NULL
);
CREATE TABLE items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name VARCHAR(100) NOT NULL UNIQUE,
  item_type VARCHAR(30) NOT NULL,
  rarity_id INTEGER NOT NULL REFERENCES rarities(id),
  consumable BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE TABLE item_effects (
  item_id INTEGER NOT NULL REFERENCES items(id),
  stat VARCHAR(20) NOT NULL,
  value INTEGER NOT NULL,
  PRIMARY KEY (item_id, stat)
);
CREATE TABLE characters (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name VARCHAR(50) NOT NULL UNIQUE,
  hp INTEGER NOT NULL, defense INTEGER NOT NULL, attack INTEGER NOT NULL
);
CREATE TABLE monsters (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name VARCHAR(50) NOT NULL UNIQUE,
  hp INTEGER NOT NULL, defense INTEGER NOT NULL, attack INTEGER NOT NULL
);
CREATE TABLE monster_drops (
  monster_id INTEGER NOT NULL REFERENCES monsters(id),
  item_id INTEGER NOT NULL REFERENCES items(id),
  PRIMARY KEY (monster_id, item_id)
);
CREATE TABLE vagues (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  start_number INTEGER NOT NULL,
  end_number INTEGER NOT NULL
);
CREATE TABLE vague_monsters (
  vague_id INTEGER NOT NULL REFERENCES vagues(id),
  monster_id INTEGER NOT NULL REFERENCES monsters(id),
  PRIMARY KEY (vague_id, monster_id)
);
CREATE TABLE difficulty (
  lap INTEGER PRIMARY KEY,
  health_multiplier DECIMAL(4,2) NOT NULL,
  attack_multiplier DECIMAL(4,2) NOT NULL,
  defense_multiplier DECIMAL(4,2) NOT NULL,
  item_multiplier DECIMAL(4,2) NOT NULL
);
CREATE TABLE scores (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  player_name VARCHAR(50) NOT NULL,
  score INTEGER NOT NULL
);
CREATE TABLE saves (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  player_name VARCHAR(50) NOT NULL,
  score INTEGER NOT NULL,
  vague_actuelle INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE save_characters (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  save_id INTEGER NOT NULL REFERENCES saves(id),
  character_id INTEGER NOT NULL REFERENCES characters(id),
  hp INTEGER NOT NULL
);
CREATE TABLE save_character_equipment (
  save_character_id INTEGER NOT NULL REFERENCES save_characters(id),
  item_id INTEGER NOT NULL REFERENCES items(id),
  PRIMARY KEY (save_character_id, item_id)
);
CREATE TABLE save_monsters (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  save_id INTEGER NOT NULL REFERENCES saves(id),
  monster_id INTEGER NOT NULL REFERENCES monsters(id),
  hp INTEGER NOT NULL
);
CREATE TABLE save_inventory (
  save_id INTEGER NOT NULL REFERENCES saves(id),
  item_id INTEGER NOT NULL REFERENCES items(id),
  quantity INTEGER NOT NULL DEFAULT 1,
  PRIMARY KEY (save_id, item_id)
);
"""

# ===== Données (identiques à db_init.py) =====
RARITIES = [("commune", 0.7), ("rare", 0.25), ("epique", 0.04), ("legendaire", 0.01)]

# (nom, type, rareté, effets, consommable)
ITEMS = [
    ("Potion de soin", "consommable", "commune", {"hp": 50}, True),
    ("Épée en fer rouillée", "arme", "commune", {"attack": 5}, False),
    ("Bouclier en bois", "armure", "commune", {"defense": 3}, False),
    ("Anneau magique", "accessoire", "rare", {"attack": 10, "defense": 5}, False),
    ("Bouclier en acier", "armure", "rare", {"defense": 10}, False),
    ("Arc long", "arme", "rare", {"attack": 12}, False),
    ("Dague empoisonnée", "arme", "epique", {"attack": 20}, False),
    ("Bouclier en mithril", "armure", "epique", {"defense": 20}, False),
    ("Excalibur", "arme", "legendaire", {"attack": 150, "defense": -50}, False),
    ("Cape d'invisibilité", "armure", "epique", {"defense": 20}, False),
    ("Bottes de vitesse", "armure", "rare", {"defense": 5, "attack": 5}, False),
    ("Lame Vorpaline", "arme", "legendaire", {"attack": 200, "defense": -500}, False),
    ("Grande potion de soin", "consommable", "rare", {"hp": 150}, True),
    ("Élixir de force", "consommable", "rare", {"attack": 10}, True),
    ("Hache de guerre", "arme", "rare", {"attack": 15}, False),
    ("Casque en fer", "armure", "commune", {"defense": 4}, False),
    ("Amulette du dragon", "accessoire", "epique", {"attack": 15, "defense": 15}, False),
    ("Bâton de l'archimage", "arme", "legendaire", {"attack": 120, "hp": 50}, False),
]
I = [it[0] for it in ITEMS]  # raccourci : I[0] = "Potion de soin", etc.

# (nom, hp, defense, attack)
CHARACTERS = [
    ("Guerrier", 100, 10, 15), ("Mage", 80, 5, 20), ("Archer", 90, 7, 18),
    ("Voleur", 85, 8, 22), ("Paladin", 110, 12, 14), ("Sorcier", 70, 3, 25),
    ("Chevalier", 120, 15, 17), ("Moine", 95, 9, 19), ("Berserker", 105, 6, 23),
    ("Chasseur", 100, 11, 16), ("Druide", 90, 8, 18), ("Nécromancien", 75, 4, 24),
    ("Barde", 85, 6, 15), ("Samouraï", 100, 10, 21), ("Templier", 115, 14, 16),
]

# (nom, hp, defense, attack, items lâchés)
MONSTERS = [
    ("Goblin", 50, 5, 10, [I[0], I[1]]),
    ("Orc", 120, 8, 20, [I[1], I[2]]),
    ("Dragon", 300, 20, 35, [I[2], I[8], I[11]]),
    ("Zombie", 70, 6, 12, [I[0], I[2]]),
    ("Troll", 200, 15, 25, [I[1], I[4]]),
    ("Spectre", 100, 10, 18, [I[3], I[9]]),
    ("Golem", 250, 25, 30, [I[4], I[7]]),
    ("Vampire", 150, 12, 22, [I[5], I[6]]),
    ("Loup-Garou", 180, 18, 28, [I[6], I[10]]),
    ("Squelette", 90, 7, 15, [I[0], I[1]]),
    ("Araignée géante", 80, 6, 14, [I[0], I[15]]),
    ("Minotaure", 220, 16, 27, [I[14], I[12]]),
    ("Liche", 200, 14, 32, [I[13], I[17]]),
    ("Hydre", 280, 19, 33, [I[16], I[8]]),
    ("Gargouille", 160, 22, 20, [I[4], I[15]]),
]

# (début, fin, monstres)
VAGUES = [
    (1, 5, ["Goblin", "Orc"]),
    (6, 10, ["Zombie", "Squelette"]),
    (11, 15, ["Troll", "Spectre"]),
    (16, 20, ["Golem", "Vampire"]),
    (21, 25, ["Loup-Garou"]),
    (26, 30, ["Dragon"]),
]

# (lap, hp, attack, defense, item)
DIFFICULTY = [
    (1, 1.0, 1.0, 1.0, 1.0), (2, 1.2, 1.1, 1.1, 1.0), (3, 1.5, 1.3, 1.2, 1.0),
    (4, 1.8, 1.5, 1.35, 1.1), (5, 2.2, 1.8, 1.5, 1.2), (6, 2.7, 2.1, 1.7, 1.3),
    (7, 3.3, 2.5, 1.9, 1.4), (8, 4.0, 3.0, 2.2, 1.5), (9, 5.0, 3.6, 2.5, 1.6),
    (10, 6.0, 4.2, 2.8, 1.8),
]

SCORES = [("Player1", 100), ("Player2", 200), ("Player3", 150)]

SAVES = [
    {"player": "Player1", "score": 100,
     "equipe": [("Guerrier", 100, [I[1], I[2]]), ("Mage", 80, [I[3]]), ("Archer", 90, [I[5]])],
     "monsters": [("Goblin", 50), ("Orc", 120)],
     "inventaire": [I[0], I[0]]},
    {"player": "Player2", "score": 200,
     "equipe": [("Paladin", 110, [I[4]]), ("Sorcier", 60, [I[16]]), ("Voleur", 85, [I[6]])],
     "monsters": [("Troll", 150), ("Spectre", 100)],
     "inventaire": [I[12], I[13]]},
    {"player": "Player3", "score": 150,
     "equipe": [("Chevalier", 120, [I[7], I[15]]), ("Druide", 90, [I[10]])],
     "monsters": [("Zombie", 70), ("Squelette", 45)],
     "inventaire": [I[0]]},
]


def get_id(cur, table, name):
    return cur.execute(f"SELECT id FROM {table} WHERE name = ?", (name,)).fetchone()[0]


def seed_items(cur):
    cur.executemany("INSERT INTO rarities (name, drop_rate) VALUES (?, ?)", RARITIES)

    for name, item_type, rarity, effects, consumable in ITEMS:
        cur.execute("INSERT INTO items (name, item_type, rarity_id, consumable) VALUES (?, ?, ?, ?)",
                    (name, item_type, get_id(cur, "rarities", rarity), consumable))
        item_id = cur.lastrowid
        for stat, value in effects.items():
            cur.execute("INSERT INTO item_effects (item_id, stat, value) VALUES (?, ?, ?)",
                        (item_id, stat, value))


def seed_monsters(cur):
    for name, hp, defense, attack, drops in MONSTERS:
        cur.execute("INSERT INTO monsters (name, hp, defense, attack) VALUES (?, ?, ?, ?)",
                    (name, hp, defense, attack))
        monster_id = cur.lastrowid
        for item in drops:
            cur.execute("INSERT INTO monster_drops (monster_id, item_id) VALUES (?, ?)",
                        (monster_id, get_id(cur, "items", item)))


def seed_vagues(cur):
    for start, end, monsters in VAGUES:
        cur.execute("INSERT INTO vagues (start_number, end_number) VALUES (?, ?)", (start, end))
        vague_id = cur.lastrowid
        for monster in monsters:
            cur.execute("INSERT INTO vague_monsters (vague_id, monster_id) VALUES (?, ?)",
                        (vague_id, get_id(cur, "monsters", monster)))


def seed_save(cur, save):
    cur.execute("INSERT INTO saves (player_name, score) VALUES (?, ?)",
                (save["player"], save["score"]))
    save_id = cur.lastrowid

    for char, hp, equipment in save["equipe"]:
        cur.execute("INSERT INTO save_characters (save_id, character_id, hp) VALUES (?, ?, ?)",
                    (save_id, get_id(cur, "characters", char), hp))
        save_character_id = cur.lastrowid
        for item in equipment:
            cur.execute("INSERT INTO save_character_equipment (save_character_id, item_id) VALUES (?, ?)",
                        (save_character_id, get_id(cur, "items", item)))

    for monster, hp in save["monsters"]:
        cur.execute("INSERT INTO save_monsters (save_id, monster_id, hp) VALUES (?, ?, ?)",
                    (save_id, get_id(cur, "monsters", monster), hp))

    for item in save["inventaire"]:
        cur.execute("""INSERT INTO save_inventory (save_id, item_id, quantity) VALUES (?, ?, 1)
                       ON CONFLICT(save_id, item_id) DO UPDATE SET quantity = quantity + 1""",
                    (save_id, get_id(cur, "items", item)))


def print_table_counts(cur):
    print(f"Base créée : {DB_PATH}")
    tables = cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name != 'sqlite_sequence'"
    ).fetchall()
    for (table,) in tables:
        count = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table}: {count} lignes")


def main():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    cur = conn.cursor()
    cur.executescript(SCHEMA)

    seed_items(cur)
    cur.executemany("INSERT INTO characters (name, hp, defense, attack) VALUES (?, ?, ?, ?)", CHARACTERS)
    seed_monsters(cur)
    seed_vagues(cur)

    cur.executemany("INSERT INTO difficulty VALUES (?, ?, ?, ?, ?)", DIFFICULTY)
    cur.executemany("INSERT INTO scores (player_name, score) VALUES (?, ?)", SCORES)

    for save in SAVES:
        seed_save(cur, save)

    conn.commit()
    print_table_counts(cur)
    conn.close()


if __name__ == "__main__":
    main()
