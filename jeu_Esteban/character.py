from abc import ABC, abstractmethod

class Entity(ABC):
    def __init__(self, name, hp, maxHp, attack, defense=0):
        self.name = name
        self.hp = hp
        self.maxHp = maxHp
        self.attack = attack
        self.defense = defense

    def __str__(self):
        return f"{self.name} - PV {self.hp}/{self.maxHp}"

    def IsAlive(self):
        return self.hp > 0  

    def TakeDamage(self, amount):
        self.hp -= max(amount - self.defense, 1)
        if self.hp < 0:
            self.hp = 0

    def Heal(self, amount):
        self.hp += amount
        if self.hp > self.maxHp:
            self.hp = self.maxHp

    def Attack(self, target):
        target.TakeDamage(self.attack)

    @abstractmethod
    def PlayTurn(self, target):
        self.Attack(target)