"""
This is the first iteration of my code for Blackjack future versions will add more features challenges
Here you play against the dealer who continues to hit while score is less than 17
The bot does the same while score is less than 16
This version is perfect for anyone learning the rules as there are no betting elements yet
There is no limit on the number of rounds within a single game
"""

import random
import os
import time


class Card():
    def __init__(self, suit, value, name=None):
        self.suit = suit
        self.value = value
        self.name = name

    def __str__(self):
        return f"{self.name or self.value} of {self.suit}"


class Deck():
    def __init__(self):
        self.deck_cards = []

    def deck_builder(self):
        names = {1: "Ace", 11: "Jack", 12: "Queen", 13: "King"}

        for suit in ["Spades", "Hearts", "Diamonds", "Clubs"]:
            for value in range(1, 14):
                self.deck_cards.append(Card(suit, value, names.get(value)))

    def __str__(self):
        return "\n".join(str(card) for card in self.deck_cards)


class Player():
    def __init__(self, name):
        self.name = name
        self.player_cards = []
        self.stand = False
        self.bust = False
        self.score = 0

    def display_hand(self):
        return ", ".join(str(card) for card in self.player_cards)

    def optimal_score(self):
        score = sum(min(card.value, 10) for card in self.player_cards)
        has_ace = any(card.value == 1 for card in self.player_cards)
        if has_ace and score + 10 <= 21:
            score += 10
        self.score = score
        return score

    def is_blackjack(self):
        return len(self.player_cards) == 2 and self.optimal_score() == 21

    def wants_hit(self):
        choice = ""
        while choice not in ("h", "s"):
            choice = input("Hit or stand? (h/s): ").strip().lower()
        return choice == "h"

    def receive(self, card):
        self.player_cards.append(card)
        score = self.optimal_score()
        if score > 21:
            self.bust = True
        if score >= 21:
            self.stand = True

    def __str__(self):
        return self.name


class Bot(Player):
    def wants_hit(self):
        return self.optimal_score() < 16


class Dealer(Player):
    def wants_hit(self):
        return self.optimal_score() < 17


class Game():
    def __init__(self, players, dealer, deck):
        self.players = players
        self.dealer = dealer
        self.deck = deck

    def game_deal(self):
        card = random.choice(self.deck.deck_cards)
        self.deck.deck_cards.remove(card)
        return card

    def setup_deal(self):
        for _ in range(2):
            for player in self.players + [self.dealer]:
                player.receive(self.game_deal())

    def clear(self):
        os.system("cls" if os.name == "nt" else "clear")

    def main_display(self, player):
        self.clear()
        print(f"--- {player}'s turn ---")
        print(f"Cards: {player.display_hand()}")
        print(f"Score: {player.optimal_score()}")
        if player is not self.dealer:
            print(f"Dealer shows: {self.dealer.player_cards[0]}")

    def take_turn(self, player):
        is_computer = isinstance(player, (Bot, Dealer))
        self.main_display(player)

        hit = player.wants_hit()
        print(f"{player} {'hits' if hit else 'stands'}.")
        if is_computer:
            time.sleep(3)

        if not hit:
            player.stand = True
            return

        player.receive(self.game_deal())

        if player.stand:
            self.main_display(player)
            if player.bust:
                print(f"{player} is bust.")
            if is_computer:
                time.sleep(3)
            else:
                input("Press Enter to continue...")

    def controller(self):
        if not self.dealer.is_blackjack():
            for player in self.players:
                while not player.stand:
                    self.take_turn(player)

            if not all(player.bust for player in self.players):
                while not self.dealer.stand:
                    self.take_turn(self.dealer)

        self.show_results()

    def show_results(self):
        self.clear()
        print("--- Results ---")
        for player in self.players + [self.dealer]:
            print(f"{player}: {player.display_hand()}. Score: {player.optimal_score()}")
        print()

        dealer = self.dealer
        for player in self.players:
            if player.bust:
                result = "loses"
            elif player.is_blackjack() != dealer.is_blackjack():
                result = "wins" if player.is_blackjack() else "loses"
            elif dealer.bust or player.score > dealer.score:
                result = "wins"
            elif player.score < dealer.score:
                result = "loses"
            else:
                result = "pushes (draw)"
            print(f"{player} {result}.")


def get_name():
    return input("Please enter your name: ")


def main():
    player_name = get_name()
    while True:
        deck = Deck()
        deck.deck_builder()

        players = [Player(player_name), Bot("Bot")]
        game = Game(players, Dealer("Dealer"), deck)
        game.setup_deal()
        game.controller()

        choice = ""
        while choice not in ("y", "n"):
            choice = input("\nPlay another round? (y/n): ").strip().lower()

        if choice == "n":
            print("Game ends!")
            break

if __name__ == "__main__":
    main()