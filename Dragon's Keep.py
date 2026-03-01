"""
Dragon's Keep - A Text-Based RPG
=================================
A dungeon-crawling adventure with combat, inventory, leveling, and branching paths.
"""

import random
import time
import sys
import os


# ──────────────────────────────────────────────
#  UTILITIES
# ──────────────────────────────────────────────

def slow_print(text, delay=0.03):
    """Print text character by character for dramatic effect."""
    for char in text:
        print(char, end='', flush=True)
        time.sleep(delay)
    print()


def divider(char="─", length=50):
    print(char * length)


def clear():
    os.system('cls' if os.name == 'nt' else 'clear')


def pause():
    input("\n  [Press Enter to continue...]")


# ──────────────────────────────────────────────
#  ITEMS
# ──────────────────────────────────────────────

class Item:
    def __init__(self, name, item_type, value, description):
        self.name = name
        self.item_type = item_type  # 'weapon', 'armor', 'potion'
        self.value = value          # damage bonus / defense bonus / heal amount
        self.description = description

    def __str__(self):
        return f"{self.name} ({self.description})"


ITEMS = {
    "rusty_sword":    Item("Rusty Sword",    "weapon", 3,  "+3 attack"),
    "iron_sword":     Item("Iron Sword",     "weapon", 6,  "+6 attack"),
    "steel_sword":    Item("Steel Sword",    "weapon", 10, "+10 attack"),
    "leather_armor":  Item("Leather Armor",  "armor",  3,  "+3 defense"),
    "chainmail":      Item("Chainmail",      "armor",  6,  "+6 defense"),
    "plate_armor":    Item("Plate Armor",    "armor",  10, "+10 defense"),
    "health_potion":  Item("Health Potion",  "potion", 30, "Restores 30 HP"),
    "elixir":         Item("Elixir",         "potion", 60, "Restores 60 HP"),
}


# ──────────────────────────────────────────────
#  ENEMIES
# ──────────────────────────────────────────────

class Enemy:
    def __init__(self, name, hp, attack, defense, xp_reward, loot=None):
        self.name = name
        self.max_hp = hp
        self.hp = hp
        self.attack = attack
        self.defense = defense
        self.xp_reward = xp_reward
        self.loot = loot  # item key or None

    def is_alive(self):
        return self.hp > 0

    def take_damage(self, damage):
        actual = max(1, damage - self.defense)
        self.hp = max(0, self.hp - actual)
        return actual

    def attack_player(self):
        return random.randint(max(1, self.attack - 2), self.attack + 2)


def make_enemy(enemy_type):
    """Factory function — returns a fresh enemy instance."""
    templates = {
        "goblin":   ("Goblin",       20, 5,  1, 15, "rusty_sword"),
        "skeleton": ("Skeleton",     30, 7,  2, 25, "health_potion"),
        "orc":      ("Orc Warrior",  50, 10, 4, 40, "iron_sword"),
        "wraith":   ("Shadow Wraith",45, 12, 3, 45, "elixir"),
        "dragon":   ("Ancient Dragon",120,18, 8, 150, "steel_sword"),
    }
    name, hp, atk, dfn, xp, loot = templates[enemy_type]
    return Enemy(name, hp, atk, dfn, xp, loot)


# ──────────────────────────────────────────────
#  PLAYER
# ──────────────────────────────────────────────

class Player:
    def __init__(self, name, char_class):
        self.name = name
        self.char_class = char_class
        self.level = 1
        self.xp = 0
        self.xp_to_next = 50

        # Base stats vary by class
        base_stats = {
            "Warrior": {"hp": 120, "attack": 12, "defense": 6},
            "Rogue":   {"hp": 90,  "attack": 15, "defense": 3},
            "Mage":    {"hp": 80,  "attack": 18, "defense": 2},
        }
        stats = base_stats[char_class]
        self.max_hp = stats["hp"]
        self.hp = self.max_hp
        self.base_attack = stats["attack"]
        self.base_defense = stats["defense"]

        self.weapon = None
        self.armor = None
        self.inventory = []  # list of Item objects (potions, misc)
        self.gold = 10

    @property
    def attack(self):
        bonus = self.weapon.value if self.weapon else 0
        return self.base_attack + bonus

    @property
    def defense(self):
        bonus = self.armor.value if self.armor else 0
        return self.base_defense + bonus

    def is_alive(self):
        return self.hp > 0

    def take_damage(self, damage):
        actual = max(1, damage - self.defense)
        self.hp = max(0, self.hp - actual)
        return actual

    def heal(self, amount):
        healed = min(amount, self.max_hp - self.hp)
        self.hp += healed
        return healed

    def gain_xp(self, amount):
        self.xp += amount
        leveled_up = False
        while self.xp >= self.xp_to_next:
            self.xp -= self.xp_to_next
            self._level_up()
            leveled_up = True
        return leveled_up

    def _level_up(self):
        self.level += 1
        self.xp_to_next = int(self.xp_to_next * 1.6)
        self.max_hp += 15
        self.hp = self.max_hp
        self.base_attack += 2
        self.base_defense += 1

    def use_potion(self):
        potions = [i for i in self.inventory if i.item_type == "potion"]
        if not potions:
            print("  You have no potions!")
            return False
        potion = potions[0]
        healed = self.heal(potion.value)
        self.inventory.remove(potion)
        print(f"  You used {potion.name} and restored {healed} HP.")
        return True

    def equip(self, item):
        if item.item_type == "weapon":
            self.weapon = item
            print(f"  Equipped {item.name}.")
        elif item.item_type == "armor":
            self.armor = item
            print(f"  Equipped {item.name}.")
        elif item.item_type == "potion":
            self.inventory.append(item)
            print(f"  Added {item.name} to inventory.")

    def show_stats(self):
        divider()
        print(f"  {self.name} the {self.char_class}  |  Level {self.level}")
        divider()
        print(f"  HP:      {self.hp}/{self.max_hp}")
        print(f"  Attack:  {self.attack}  (base {self.base_attack} + weapon {self.weapon.value if self.weapon else 0})")
        print(f"  Defense: {self.defense}  (base {self.base_defense} + armor {self.armor.value if self.armor else 0})")
        print(f"  XP:      {self.xp}/{self.xp_to_next}")
        print(f"  Gold:    {self.gold}")
        print(f"  Weapon:  {self.weapon or 'None'}")
        print(f"  Armor:   {self.armor or 'None'}")
        potions = [i.name for i in self.inventory if i.item_type == "potion"]
        print(f"  Potions: {', '.join(potions) if potions else 'None'}")
        divider()


# ──────────────────────────────────────────────
#  COMBAT
# ──────────────────────────────────────────────

def combat(player, enemy):
    """Turn-based combat loop. Returns True if player wins."""
    print(f"\n  ⚔  A {enemy.name} appears!")
    divider("·")

    while player.is_alive() and enemy.is_alive():
        print(f"\n  Your HP: {player.hp}/{player.max_hp}  |  {enemy.name} HP: {enemy.hp}/{enemy.max_hp}")
        print("\n  What will you do?")
        print("    [1] Attack")
        print("    [2] Use Potion")
        print("    [3] Flee")

        choice = input("\n  > ").strip()

        if choice == "1":
            # Player attacks
            roll = random.randint(max(1, player.attack - 3), player.attack + 3)
            dealt = enemy.take_damage(roll)
            print(f"\n  You strike the {enemy.name} for {dealt} damage!")

            if not enemy.is_alive():
                break

            # Enemy attacks back
            raw = enemy.attack_player()
            taken = player.take_damage(raw)
            print(f"  The {enemy.name} hits you for {taken} damage!")

        elif choice == "2":
            player.use_potion()
            # Enemy still gets a free attack
            raw = enemy.attack_player()
            taken = player.take_damage(raw)
            print(f"  The {enemy.name} hits you for {taken} damage while you drink!")

        elif choice == "3":
            if random.random() < 0.45:
                print("\n  You successfully fled!")
                return False
            else:
                print("\n  You couldn't escape!")
                raw = enemy.attack_player()
                taken = player.take_damage(raw)
                print(f"  The {enemy.name} hits you for {taken} damage!")
        else:
            print("  Invalid choice.")

    if player.is_alive():
        print(f"\n  ✓ You defeated the {enemy.name}!")
        leveled = player.gain_xp(enemy.xp_reward)
        print(f"  +{enemy.xp_reward} XP")
        if leveled:
            slow_print(f"\n  ★ LEVEL UP! You are now level {player.level}! HP fully restored.")

        # Loot drop
        if enemy.loot and random.random() < 0.65:
            loot_item = ITEMS[enemy.loot]
            print(f"\n  The {enemy.name} dropped: {loot_item.name}!")
            print("    [1] Pick up  [2] Leave it")
            if input("  > ").strip() == "1":
                player.equip(loot_item)

        gold_drop = random.randint(5, 20)
        player.gold += gold_drop
        print(f"  You found {gold_drop} gold.")
        return True
    else:
        return False


# ──────────────────────────────────────────────
#  SHOP
# ──────────────────────────────────────────────

def visit_shop(player):
    shop_stock = [
        (ITEMS["iron_sword"],    25),
        (ITEMS["steel_sword"],   50),
        (ITEMS["chainmail"],     25),
        (ITEMS["plate_armor"],   50),
        (ITEMS["health_potion"], 15),
        (ITEMS["elixir"],        30),
    ]

    while True:
        divider()
        print("  🏪  MERCHANT'S SHOP")
        divider()
        print(f"  Your gold: {player.gold}\n")
        for i, (item, price) in enumerate(shop_stock, 1):
            print(f"  [{i}] {item.name:<20} {price} gold  —  {item.description}")
        print("  [0] Leave shop")
        divider()

        choice = input("  > ").strip()
        if choice == "0":
            break
        if choice.isdigit() and 1 <= int(choice) <= len(shop_stock):
            item, price = shop_stock[int(choice) - 1]
            if player.gold >= price:
                player.gold -= price
                player.equip(item)
            else:
                print("  Not enough gold!")
        else:
            print("  Invalid choice.")


# ──────────────────────────────────────────────
#  ROOMS / STORY
# ──────────────────────────────────────────────

def room_entrance(player):
    slow_print("\n  You stand before Dragon's Keep — a crumbling fortress shrouded in mist.")
    slow_print("  Legends say a dragon guards a hoard of unimaginable wealth within.")
    slow_print("  You tighten your grip on your weapon and push open the iron gate...\n")
    pause()


def room_courtyard(player):
    slow_print("\n  The courtyard is littered with bones. Three goblins spot you instantly.")
    divider("·")
    for _ in range(3):
        enemy = make_enemy("goblin")
        result = combat(player, enemy)
        if not player.is_alive():
            return False
        if not result:
            slow_print("  You fled back to the entrance. The goblins eye you warily.")
            return True
    slow_print("\n  The courtyard is clear. A merchant huddles in the corner, relieved.")
    print("\n  Merchant: 'Thank the gods! Please, take a look at my wares.'")
    print("    [1] Visit shop  [2] Continue")
    if input("  > ").strip() == "1":
        visit_shop(player)
    return True


def room_dungeon(player):
    slow_print("\n  You descend into the dungeon. The air is cold and damp.")
    slow_print("  Torches flicker as skeletal warriors rise from the shadows...\n")
    pause()

    enemies = [make_enemy("skeleton"), make_enemy("skeleton"), make_enemy("orc")]
    for enemy in enemies:
        result = combat(player, enemy)
        if not player.is_alive():
            return False

    slow_print("\n  You find a locked chest. Inside: a healing elixir!")
    player.equip(ITEMS["elixir"])

    slow_print("\n  A strange mist fills the corridor ahead. Something unnatural lurks there.")
    print("\n    [1] Press on  [2] Rest here (+20 HP) and continue")
    if input("  > ").strip() == "2":
        healed = player.heal(20)
        print(f"  You rest and recover {healed} HP.")

    return True


def room_tower(player):
    slow_print("\n  The tower staircase spirals upward endlessly.")
    slow_print("  Halfway up, a Shadow Wraith materialises, blocking your path!\n")
    pause()

    wraith = make_enemy("wraith")
    result = combat(player, wraith)
    if not player.is_alive():
        return False

    slow_print("\n  You reach the top of the tower. Through a cracked window")
    slow_print("  you can see the dragon's lair below — a massive cave entrance.")
    slow_print("  You also spot a suit of plate armor hanging on the wall.\n")
    print("    [1] Take the armor  [2] Leave it")
    if input("  > ").strip() == "1":
        player.equip(ITEMS["plate_armor"])

    return True


def room_dragon_lair(player):
    slow_print("\n  You enter the lair. The heat is overwhelming.")
    slow_print("  Mountains of gold coins fill the cavern floor.")
    slow_print("  Then — two enormous eyes open in the darkness.\n")
    slow_print("  'Another mortal comes to die,' the dragon rumbles.")
    slow_print("  'So be it.'\n")
    pause()

    dragon = make_enemy("dragon")
    result = combat(player, dragon)
    if not player.is_alive():
        return False

    return True


def ending_victory(player):
    clear()
    divider("═")
    slow_print("\n  ★★★  VICTORY  ★★★\n", delay=0.05)
    slow_print(f"  {player.name} stands triumphant over the slain dragon.")
    slow_print("  Gold coins cascade around you as the beast crumbles to ash.")
    slow_print("  The kingdom will remember this day for a thousand years.\n")
    divider("═")
    print(f"\n  Final Stats:")
    player.show_stats()


def ending_defeat(player):
    clear()
    divider("═")
    slow_print("\n  ✖  YOU HAVE FALLEN  ✖\n", delay=0.05)
    slow_print(f"  {player.name}'s adventure ends here in the darkness of Dragon's Keep.")
    slow_print("  Perhaps another hero will rise to finish what you started...\n")
    divider("═")


# ──────────────────────────────────────────────
#  CHARACTER CREATION
# ──────────────────────────────────────────────

def create_character():
    clear()
    divider("═")
    slow_print("  DRAGON'S KEEP", delay=0.05)
    slow_print("  A Text-Based RPG Adventure", delay=0.03)
    divider("═")

    print("\n  Enter your hero's name: ", end='')
    name = input().strip() or "Hero"

    print("\n  Choose your class:")
    print("    [1] Warrior  — High HP, balanced attack, strong defense")
    print("    [2] Rogue    — Low HP, high attack, weak defense")
    print("    [3] Mage     — Lowest HP, highest attack, minimal defense")

    classes = {"1": "Warrior", "2": "Rogue", "3": "Mage"}
    while True:
        choice = input("\n  > ").strip()
        if choice in classes:
            char_class = classes[choice]
            break
        print("  Please enter 1, 2, or 3.")

    player = Player(name, char_class)

    # Starting gear
    player.equip(ITEMS["rusty_sword"])
    player.equip(ITEMS["leather_armor"])
    player.equip(ITEMS["health_potion"])

    slow_print(f"\n  Welcome, {name} the {char_class}!")
    slow_print("  You begin with a Rusty Sword, Leather Armor, and one Health Potion.\n")
    pause()
    return player


# ──────────────────────────────────────────────
#  MAIN GAME LOOP
# ──────────────────────────────────────────────

def main():
    player = create_character()

    rooms = [
        ("The Entrance",   room_entrance),
        ("The Courtyard",  room_courtyard),
        ("The Dungeon",    room_dungeon),
        ("The Tower",      room_tower),
        ("The Dragon Lair",room_dragon_lair),
    ]

    for room_name, room_func in rooms:
        clear()
        divider("═")
        print(f"  📍  {room_name}")
        divider("═")

        result = room_func(player)

        if not player.is_alive():
            ending_defeat(player)
            return

        # Between rooms: offer to view stats
        if room_name not in ("The Entrance", "The Dragon Lair"):
            print("\n  [S] View stats  [Any key] Continue")
            if input("  > ").strip().lower() == 's':
                player.show_stats()
                pause()

    ending_victory(player)


if __name__ == "__main__":
    main()