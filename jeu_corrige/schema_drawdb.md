# Untitled Diagram documentation
## Summary

- [Introduction](#introduction)
- [Database Type](#database-type)
- [Table Structure](#table-structure)
	- [rarities](#rarities)
	- [items](#items)
	- [item_effects](#item_effects)
	- [characters](#characters)
	- [monsters](#monsters)
	- [monster_drops](#monster_drops)
	- [vagues](#vagues)
	- [vague_monsters](#vague_monsters)
	- [difficulty](#difficulty)
	- [scores](#scores)
	- [saves](#saves)
	- [save_characters](#save_characters)
	- [save_character_equipment](#save_character_equipment)
	- [save_monsters](#save_monsters)
	- [save_inventory](#save_inventory)
- [Relationships](#relationships)
- [Database Diagram](#database-diagram)

## Introduction

## Database type

- **Database system:** MySQL
## Table structure

### rarities

| Name          | Type         | Settings                   | References | Note |
| ------------- | ------------ | -------------------------- | ---------- | ---- |
| **id**        | INTEGER      | 🔑 PK, null, autoincrement |            |      |
| **name**      | VARCHAR(50)  | not null, unique           |            |      |
| **drop_rate** | DECIMAL(4,2) | not null                   |            |      | 


### items

| Name           | Type         | Settings                   | References                  | Note |
| -------------- | ------------ | -------------------------- | --------------------------- | ---- |
| **id**         | INTEGER      | 🔑 PK, null, autoincrement |                             |      |
| **name**       | VARCHAR(100) | not null, unique           |                             |      |
| **item_type**  | VARCHAR(30)  | not null                   |                             |      |
| **rarity_id**  | INTEGER      | not null                   | fk_items_rarity_id_rarities |      |
| **consumable** | BOOLEAN      | not null, default: false   |                             |      | 


### item_effects

| Name        | Type        | Settings        | References                    | Note |
| ----------- | ----------- | --------------- | ----------------------------- | ---- |
| **item_id** | INTEGER     | 🔑 PK, not null | fk_item_effects_item_id_items |      |
| **stat**    | VARCHAR(20) | 🔑 PK, not null |                               |      |
| **value**   | INTEGER     | not null        |                               |      | 


### characters

| Name        | Type        | Settings                   | References | Note |
| ----------- | ----------- | -------------------------- | ---------- | ---- |
| **id**      | INTEGER     | 🔑 PK, null, autoincrement |            |      |
| **name**    | VARCHAR(50) | not null, unique           |            |      |
| **hp**      | INTEGER     | not null                   |            |      |
| **defense** | INTEGER     | not null                   |            |      |
| **attack**  | INTEGER     | not null                   |            |      | 


### monsters

| Name        | Type        | Settings                   | References | Note |
| ----------- | ----------- | -------------------------- | ---------- | ---- |
| **id**      | INTEGER     | 🔑 PK, null, autoincrement |            |      |
| **name**    | VARCHAR(50) | not null, unique           |            |      |
| **hp**      | INTEGER     | not null                   |            |      |
| **defense** | INTEGER     | not null                   |            |      |
| **attack**  | INTEGER     | not null                   |            |      | 


### monster_drops

| Name           | Type    | Settings        | References                           | Note |
| -------------- | ------- | --------------- | ------------------------------------ | ---- |
| **monster_id** | INTEGER | 🔑 PK, not null | fk_monster_drops_monster_id_monsters |      |
| **item_id**    | INTEGER | 🔑 PK, not null | fk_monster_drops_item_id_items       |      | 


### vagues

| Name             | Type    | Settings                   | References | Note |
| ---------------- | ------- | -------------------------- | ---------- | ---- |
| **id**           | INTEGER | 🔑 PK, null, autoincrement |            |      |
| **start_number** | INTEGER | not null                   |            |      |
| **end_number**   | INTEGER | not null                   |            |      | 


### vague_monsters

| Name           | Type    | Settings        | References                            | Note |
| -------------- | ------- | --------------- | ------------------------------------- | ---- |
| **vague_id**   | INTEGER | 🔑 PK, not null | fk_vague_monsters_vague_id_vagues     |      |
| **monster_id** | INTEGER | 🔑 PK, not null | fk_vague_monsters_monster_id_monsters |      | 


### difficulty

| Name                   | Type         | Settings    | References | Note |
| ---------------------- | ------------ | ----------- | ---------- | ---- |
| **lap**                | INTEGER      | 🔑 PK, null |            |      |
| **health_multiplier**  | DECIMAL(4,2) | not null    |            |      |
| **attack_multiplier**  | DECIMAL(4,2) | not null    |            |      |
| **defense_multiplier** | DECIMAL(4,2) | not null    |            |      |
| **item_multiplier**    | DECIMAL(4,2) | not null    |            |      | 


### scores

| Name            | Type        | Settings                   | References | Note |
| --------------- | ----------- | -------------------------- | ---------- | ---- |
| **id**          | INTEGER     | 🔑 PK, null, autoincrement |            |      |
| **player_name** | VARCHAR(50) | not null                   |            |      |
| **score**       | INTEGER     | not null                   |            |      | 


### saves

| Name            | Type        | Settings                   | References | Note |
| --------------- | ----------- | -------------------------- | ---------- | ---- |
| **id**          | INTEGER     | 🔑 PK, null, autoincrement |            |      |
| **player_name** | VARCHAR(50) | not null                   |            |      |
| **score**       | INTEGER     | not null                   |            |      | 


### save_characters

| Name             | Type    | Settings                   | References                                 | Note |
| ---------------- | ------- | -------------------------- | ------------------------------------------ | ---- |
| **id**           | INTEGER | 🔑 PK, null, autoincrement |                                            |      |
| **save_id**      | INTEGER | not null                   | fk_save_characters_save_id_saves           |      |
| **character_id** | INTEGER | not null                   | fk_save_characters_character_id_characters |      |
| **hp**           | INTEGER | not null                   |                                            |      | 


### save_character_equipment

| Name                  | Type    | Settings        | References                                                    | Note |
| --------------------- | ------- | --------------- | ------------------------------------------------------------- | ---- |
| **save_character_id** | INTEGER | 🔑 PK, not null | fk_save_character_equipment_save_character_id_save_characters |      |
| **item_id**           | INTEGER | 🔑 PK, not null | fk_save_character_equipment_item_id_items                     |      | 


### save_monsters

| Name           | Type    | Settings                   | References                           | Note |
| -------------- | ------- | -------------------------- | ------------------------------------ | ---- |
| **id**         | INTEGER | 🔑 PK, null, autoincrement |                                      |      |
| **save_id**    | INTEGER | not null                   | fk_save_monsters_save_id_saves       |      |
| **monster_id** | INTEGER | not null                   | fk_save_monsters_monster_id_monsters |      |
| **hp**         | INTEGER | not null                   |                                      |      | 


### save_inventory

| Name         | Type    | Settings             | References                      | Note |
| ------------ | ------- | -------------------- | ------------------------------- | ---- |
| **save_id**  | INTEGER | 🔑 PK, not null      | fk_save_inventory_save_id_saves |      |
| **item_id**  | INTEGER | 🔑 PK, not null      | fk_save_inventory_item_id_items |      |
| **quantity** | INTEGER | not null, default: 1 |                                 |      | 


## Relationships

- **items to rarities**: many_to_one
- **item_effects to items**: many_to_one
- **monster_drops to monsters**: many_to_one
- **monster_drops to items**: many_to_one
- **vague_monsters to vagues**: many_to_one
- **vague_monsters to monsters**: many_to_one
- **save_characters to saves**: many_to_one
- **save_characters to characters**: many_to_one
- **save_character_equipment to save_characters**: many_to_one
- **save_character_equipment to items**: many_to_one
- **save_monsters to saves**: many_to_one
- **save_monsters to monsters**: many_to_one
- **save_inventory to saves**: many_to_one
- **save_inventory to items**: many_to_one

## Database Diagram

```mermaid
erDiagram
	items }o--|| rarities : references
	item_effects }o--|| items : references
	monster_drops }o--|| monsters : references
	monster_drops }o--|| items : references
	vague_monsters }o--|| vagues : references
	vague_monsters }o--|| monsters : references
	save_characters }o--|| saves : references
	save_characters }o--|| characters : references
	save_character_equipment }o--|| save_characters : references
	save_character_equipment }o--|| items : references
	save_monsters }o--|| saves : references
	save_monsters }o--|| monsters : references
	save_inventory }o--|| saves : references
	save_inventory }o--|| items : references

	rarities {
		INTEGER id
		VARCHAR(50) name
		DECIMAL(4,2) drop_rate
	}

	items {
		INTEGER id
		VARCHAR(100) name
		VARCHAR(30) item_type
		INTEGER rarity_id
		BOOLEAN consumable
	}

	item_effects {
		INTEGER item_id
		VARCHAR(20) stat
		INTEGER value
	}

	characters {
		INTEGER id
		VARCHAR(50) name
		INTEGER hp
		INTEGER defense
		INTEGER attack
	}

	monsters {
		INTEGER id
		VARCHAR(50) name
		INTEGER hp
		INTEGER defense
		INTEGER attack
	}

	monster_drops {
		INTEGER monster_id
		INTEGER item_id
	}

	vagues {
		INTEGER id
		INTEGER start_number
		INTEGER end_number
	}

	vague_monsters {
		INTEGER vague_id
		INTEGER monster_id
	}

	difficulty {
		INTEGER lap
		DECIMAL(4,2) health_multiplier
		DECIMAL(4,2) attack_multiplier
		DECIMAL(4,2) defense_multiplier
		DECIMAL(4,2) item_multiplier
	}

	scores {
		INTEGER id
		VARCHAR(50) player_name
		INTEGER score
	}

	saves {
		INTEGER id
		VARCHAR(50) player_name
		INTEGER score
	}

	save_characters {
		INTEGER id
		INTEGER save_id
		INTEGER character_id
		INTEGER hp
	}

	save_character_equipment {
		INTEGER save_character_id
		INTEGER item_id
	}

	save_monsters {
		INTEGER id
		INTEGER save_id
		INTEGER monster_id
		INTEGER hp
	}

	save_inventory {
		INTEGER save_id
		INTEGER item_id
		INTEGER quantity
	}
```