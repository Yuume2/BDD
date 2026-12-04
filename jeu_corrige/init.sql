CREATE TABLE IF NOT EXISTS `rarities` (
	`id` INTEGER AUTO_INCREMENT,
	`name` VARCHAR(50) NOT NULL UNIQUE,
	`drop_rate` DECIMAL(4,2) NOT NULL,
	PRIMARY KEY(`id`)
);


CREATE TABLE IF NOT EXISTS `items` (
	`id` INTEGER AUTO_INCREMENT,
	`name` VARCHAR(100) NOT NULL UNIQUE,
	`item_type` VARCHAR(30) NOT NULL,
	`rarity_id` INTEGER NOT NULL,
	`consumable` BOOLEAN NOT NULL DEFAULT false,
	PRIMARY KEY(`id`)
);


CREATE TABLE IF NOT EXISTS `item_effects` (
	`item_id` INTEGER NOT NULL,
	`stat` VARCHAR(20) NOT NULL,
	`value` INTEGER NOT NULL,
	PRIMARY KEY(`item_id`, `stat`)
);


CREATE TABLE IF NOT EXISTS `characters` (
	`id` INTEGER AUTO_INCREMENT,
	`name` VARCHAR(50) NOT NULL UNIQUE,
	`hp` INTEGER NOT NULL,
	`defense` INTEGER NOT NULL,
	`attack` INTEGER NOT NULL,
	PRIMARY KEY(`id`)
);


CREATE TABLE IF NOT EXISTS `monsters` (
	`id` INTEGER AUTO_INCREMENT,
	`name` VARCHAR(50) NOT NULL UNIQUE,
	`hp` INTEGER NOT NULL,
	`defense` INTEGER NOT NULL,
	`attack` INTEGER NOT NULL,
	PRIMARY KEY(`id`)
);


CREATE TABLE IF NOT EXISTS `monster_drops` (
	`monster_id` INTEGER NOT NULL,
	`item_id` INTEGER NOT NULL,
	PRIMARY KEY(`monster_id`, `item_id`)
);


CREATE TABLE IF NOT EXISTS `vagues` (
	`id` INTEGER AUTO_INCREMENT,
	`start_number` INTEGER NOT NULL,
	`end_number` INTEGER NOT NULL,
	PRIMARY KEY(`id`)
);


CREATE TABLE IF NOT EXISTS `vague_monsters` (
	`vague_id` INTEGER NOT NULL,
	`monster_id` INTEGER NOT NULL,
	PRIMARY KEY(`vague_id`, `monster_id`)
);


CREATE TABLE IF NOT EXISTS `difficulty` (
	`lap` INTEGER,
	`health_multiplier` DECIMAL(4,2) NOT NULL,
	`attack_multiplier` DECIMAL(4,2) NOT NULL,
	`defense_multiplier` DECIMAL(4,2) NOT NULL,
	`item_multiplier` DECIMAL(4,2) NOT NULL,
	PRIMARY KEY(`lap`)
);


CREATE TABLE IF NOT EXISTS `scores` (
	`id` INTEGER AUTO_INCREMENT,
	`player_name` VARCHAR(50) NOT NULL,
	`score` INTEGER NOT NULL,
	PRIMARY KEY(`id`)
);


CREATE TABLE IF NOT EXISTS `saves` (
	`id` INTEGER AUTO_INCREMENT,
	`player_name` VARCHAR(50) NOT NULL,
	`score` INTEGER NOT NULL,
	PRIMARY KEY(`id`)
);


CREATE TABLE IF NOT EXISTS `save_characters` (
	`id` INTEGER AUTO_INCREMENT,
	`save_id` INTEGER NOT NULL,
	`character_id` INTEGER NOT NULL,
	`hp` INTEGER NOT NULL,
	PRIMARY KEY(`id`)
);


CREATE TABLE IF NOT EXISTS `save_character_equipment` (
	`save_character_id` INTEGER NOT NULL,
	`item_id` INTEGER NOT NULL,
	PRIMARY KEY(`save_character_id`, `item_id`)
);


CREATE TABLE IF NOT EXISTS `save_monsters` (
	`id` INTEGER AUTO_INCREMENT,
	`save_id` INTEGER NOT NULL,
	`monster_id` INTEGER NOT NULL,
	`hp` INTEGER NOT NULL,
	PRIMARY KEY(`id`)
);


CREATE TABLE IF NOT EXISTS `save_inventory` (
	`save_id` INTEGER NOT NULL,
	`item_id` INTEGER NOT NULL,
	`quantity` INTEGER NOT NULL DEFAULT 1,
	PRIMARY KEY(`save_id`, `item_id`)
);


ALTER TABLE `items`
ADD FOREIGN KEY(`rarity_id`) REFERENCES `rarities`(`id`)
ON UPDATE NO ACTION ON DELETE NO ACTION;
ALTER TABLE `item_effects`
ADD FOREIGN KEY(`item_id`) REFERENCES `items`(`id`)
ON UPDATE NO ACTION ON DELETE NO ACTION;
ALTER TABLE `monster_drops`
ADD FOREIGN KEY(`monster_id`) REFERENCES `monsters`(`id`)
ON UPDATE NO ACTION ON DELETE NO ACTION;
ALTER TABLE `monster_drops`
ADD FOREIGN KEY(`item_id`) REFERENCES `items`(`id`)
ON UPDATE NO ACTION ON DELETE NO ACTION;
ALTER TABLE `vague_monsters`
ADD FOREIGN KEY(`vague_id`) REFERENCES `vagues`(`id`)
ON UPDATE NO ACTION ON DELETE NO ACTION;
ALTER TABLE `vague_monsters`
ADD FOREIGN KEY(`monster_id`) REFERENCES `monsters`(`id`)
ON UPDATE NO ACTION ON DELETE NO ACTION;
ALTER TABLE `save_characters`
ADD FOREIGN KEY(`save_id`) REFERENCES `saves`(`id`)
ON UPDATE NO ACTION ON DELETE NO ACTION;
ALTER TABLE `save_characters`
ADD FOREIGN KEY(`character_id`) REFERENCES `characters`(`id`)
ON UPDATE NO ACTION ON DELETE NO ACTION;
ALTER TABLE `save_character_equipment`
ADD FOREIGN KEY(`save_character_id`) REFERENCES `save_characters`(`id`)
ON UPDATE NO ACTION ON DELETE NO ACTION;
ALTER TABLE `save_character_equipment`
ADD FOREIGN KEY(`item_id`) REFERENCES `items`(`id`)
ON UPDATE NO ACTION ON DELETE NO ACTION;
ALTER TABLE `save_monsters`
ADD FOREIGN KEY(`save_id`) REFERENCES `saves`(`id`)
ON UPDATE NO ACTION ON DELETE NO ACTION;
ALTER TABLE `save_monsters`
ADD FOREIGN KEY(`monster_id`) REFERENCES `monsters`(`id`)
ON UPDATE NO ACTION ON DELETE NO ACTION;
ALTER TABLE `save_inventory`
ADD FOREIGN KEY(`save_id`) REFERENCES `saves`(`id`)
ON UPDATE NO ACTION ON DELETE NO ACTION;
ALTER TABLE `save_inventory`
ADD FOREIGN KEY(`item_id`) REFERENCES `items`(`id`)
ON UPDATE NO ACTION ON DELETE NO ACTION;