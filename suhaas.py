#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import random
import time
import json
from dataclasses import dataclass, asdict

# ---------------- Colors & Emojis ----------------
class Colors:
    HEADER = "\033[95m"
    OKBLUE = "\033[94m"
    OKCYAN = "\033[96m"
    OKGREEN = "\033[92m"
    WARNING = "\033[93m"
    FAIL = "\033[91m"
    ENDC = "\033[0m"
    BOLD = "\033[1m"

EMOJIS = {
    "rock": "✊",
    "paper": "✋",
    "scissors": "✌️",
    "lizard": "🦎",
    "spock": "🖖",
}

# ---------------- Data Classes ----------------
@dataclass
class Stats:
    wins: int = 0
    losses: int = 0
    ties: int = 0
    streak: int = 0
    best_streak: int = 0
    games_played: int = 0

    def record_result(self, result: str):
        self.games_played += 1
        if result == "win":
            self.wins += 1
            self.streak += 1
            if self.streak > self.best_streak:
                self.best_streak = self.streak
        elif result == "loss":
            self.losses += 1
            self.streak = 0
        elif result == "tie":
            self.ties += 1

    def win_rate(self):
        if self.games_played == 0:
            return 0.0
        return round((self.wins / self.games_played) * 100, 2)

    def reset(self):
        self.wins = self.losses = self.ties = self.streak = self.best_streak = self.games_played = 0

@dataclass
class Settings:
    difficulty: str = "easy"
    extended: bool = False   # Default = RPS (classic)
    use_emojis: bool = True
    use_colors: bool = True
    best_of_default: int = 1

# ---------------- Game Class ----------------
class RPSGame:
    def __init__(self):
        self.stats = Stats()
        self.settings = Settings()
        self.user_history = []
        self.username = "Player"
        self.load_data()

    # ----- Persistence -----
    def save_data(self):
        data = {"stats": asdict(self.stats), "settings": asdict(self.settings)}
        with open("rps_data.json", "w") as f:
            json.dump(data, f)

    def load_data(self):
        if os.path.exists("rps_data.json"):
            with open("rps_data.json", "r") as f:
                try:
                    data = json.load(f)
                    self.stats = Stats(**data.get("stats", {}))
                    self.settings = Settings(**data.get("settings", {}))
                except Exception:
                    pass

    # ----- Display Helpers -----
    def colored(self, text, color):
        return f"{color}{text}{Colors.ENDC}" if self.settings.use_colors else text

    def emoji(self, move):
        return EMOJIS.get(move, "") if self.settings.use_emojis else ""

    def print_banner(self):
        banner = r"""
   ____            _        ____                      
  |  _ \ ___  __ _| |_ ___ / ___| _ __   ___ ___  ___ 
  | |_) / _ \/ _` | __/ _ \ |  _ | '_ \ / __/ _ \/ __|
  |  _ <  __/ (_| | ||  __/ |_| || | | | (_|  __/\__ \
  |_| \_\___|\__,_|\__\___|\____||_| |_|\___\___||___/
        """
        print(self.colored(banner, Colors.HEADER))
        print(self.colored("\nARE YOU READY? (YES/NO)", Colors.BOLD))

    # ----- Startup Ready Prompt -----
    def startup(self):
        self.print_banner()
        while True:
            ans = input("> ").strip().lower()
            if ans in ["yes", "y"]:
                print(self.colored("\n🔥 Great! Let’s begin the battle! 🔥\n", Colors.OKGREEN))
                self.username = input("Enter your name: ").strip() or "Player"
                self.main_menu()
                break
            elif ans in ["no", "n"]:
                print(self.colored("\n👋 Okay, maybe next time. Bye!", Colors.FAIL))
                exit()
            else:
                print(self.colored("Please type YES or NO.", Colors.WARNING))

    # ----- Moves -----
    def valid_moves(self):
        return ["rock", "paper", "scissors", "lizard", "spock"] if self.settings.extended else ["rock", "paper", "scissors"]

    def beats(self, a, b):
        rules = {
            "rock": ["scissors", "lizard"],
            "paper": ["rock", "spock"],
            "scissors": ["paper", "lizard"],
            "lizard": ["paper", "spock"],
            "spock": ["rock", "scissors"],
        }
        return b in rules[a]

    def determine_winner(self, player, comp):
        if player == comp:
            return "tie"
        elif self.beats(player, comp):
            return "win"
        else:
            return "loss"

    def computer_choice(self):
        moves = self.valid_moves()
        difficulty = self.settings.difficulty
        if difficulty == "easy":
            return random.choice(moves)
        elif difficulty == "hard":
            if self.user_history:
                last = self.user_history[-1]
                counters = [m for m in moves if self.beats(m, last)]
                if counters:
                    return random.choice(counters)
            return random.choice(moves)
        elif difficulty == "adaptive":
            if self.user_history:
                common = max(set(self.user_history), key=self.user_history.count)
                counters = [m for m in moves if self.beats(m, common)]
                if counters:
                    return random.choice(counters)
            return random.choice(moves)
        else:
            return random.choice(moves)

    # ----- Gameplay -----
    def suspense(self):
        for _ in range(3):
            print(".", end="", flush=True)
            time.sleep(0.5)
        print()

    def play_single_round(self):
        comp = self.computer_choice()
        moves = self.valid_moves()
        print(self.colored(f"\nChoose your move ({', '.join(moves)}):", Colors.OKBLUE))
        choice = input("> ").strip().lower()
        aliases = {"r": "rock", "p": "paper", "s": "scissors", "l": "lizard", "sp": "spock"}
        choice = aliases.get(choice, choice)
        if choice not in moves:
            print(self.colored("Invalid move!", Colors.FAIL))
            return
        self.user_history.append(choice)
        print(self.colored("Computer has chosen!", Colors.WARNING))
        self.suspense()
        print(f"{self.username} chose {choice} {self.emoji(choice)}")
        print(f"Computer chose {comp} {self.emoji(comp)}")
        result = self.determine_winner(choice, comp)
        if result == "win":
            print(self.colored("You win!", Colors.OKGREEN))
        elif result == "loss":
            print(self.colored("You lose!", Colors.FAIL))
        else:
            print(self.colored("It's a tie!", Colors.WARNING))
        self.stats.record_result(result)
        self.save_data()

    def play_match(self, rounds):
        pwins = ploss = ties = 0
        for i in range(rounds):
            print(self.colored(f"\n--- Round {i+1} of {rounds} ---", Colors.OKCYAN))
            self.play_single_round()
            pwins, ploss, ties = self.stats.wins, self.stats.losses, self.stats.ties
        print(self.colored(f"\n=== Match Summary ===", Colors.BOLD))
        print(f"Wins: {pwins}, Losses: {ploss}, Ties: {ties}")
        if pwins > ploss:
            print(self.colored("🎉 You won the match!", Colors.OKGREEN))
        elif ploss > pwins:
            print(self.colored("😞 You lost the match!", Colors.FAIL))
        else:
            print(self.colored("🤝 It's a tie overall!", Colors.WARNING))

    # ----- Menus -----
    def show_stats(self):
        print(self.colored("\n=== Stats ===", Colors.OKCYAN))
        print(f"Games Played: {self.stats.games_played}")
        print(f"Wins: {self.stats.wins}, Losses: {self.stats.losses}, Ties: {self.stats.ties}")
        print(f"Current Streak: {self.stats.streak}")
        print(f"Best Streak: {self.stats.best_streak}")
        print(f"Win Rate: {self.stats.win_rate()}%")

    def settings_menu(self):
        while True:
            print(self.colored("\n=== Settings ===", Colors.OKCYAN))
            print(f"1. Difficulty (current: {self.settings.difficulty})")
            print(f"2. Mode (current: {'RPSLS' if self.settings.extended else 'RPS'})")
            print(f"3. Toggle Emojis (currently: {'ON' if self.settings.use_emojis else 'OFF'})")
            print(f"4. Toggle Colors (currently: {'ON' if self.settings.use_colors else 'OFF'})")
            print(f"5. Default Best-of (current: {self.settings.best_of_default})")
            print("6. Back")
            choice = input("> ").strip()
            if choice == "1":
                print("Choose difficulty: 1=Easy, 2=Hard, 3=Adaptive")
                d = input("> ").strip()
                if d == "1":
                    self.settings.difficulty = "easy"
                elif d == "2":
                    self.settings.difficulty = "hard"
                elif d == "3":
                    self.settings.difficulty = "adaptive"
            elif choice == "2":
                self.settings.extended = not self.settings.extended
                print("Mode switched!")
            elif choice == "3":
                self.settings.use_emojis = not self.settings.use_emojis
            elif choice == "4":
                self.settings.use_colors = not self.settings.use_colors
            elif choice == "5":
                try:
                    best = int(input("Enter default best-of (1/3/5): ").strip())
                    if best in [1, 3, 5]:
                        self.settings.best_of_default = best
                except ValueError:
                    pass
            elif choice == "6":
                break
            self.save_data()

    def help_menu(self):
        print(self.colored("\n=== How to Play ===", Colors.OKCYAN))
        print("Rock–Paper–Scissors:")
        print(" Rock beats Scissors, Scissors beats Paper, Paper beats Rock.")
        print("Extended (RPSLS): Lizard and Spock added.")
        print(" Rock crushes Lizard, Lizard poisons Spock, Spock smashes Scissors, etc.")

    def main_menu(self):
        while True:
            print(self.colored("\n=== Main Menu ===", Colors.OKCYAN))
            print("1. Play a round")
            print("2. Best-of match")
            print("3. Show stats")
            print("4. Settings")
            print("5. Help / Rules")
            print("6. Reset stats")
            print("7. Exit")
            choice = input("> ").strip()
            if choice == "1":
                self.play_single_round()
            elif choice == "2":
                print("Best of how many rounds? (1/3/5)")
                r = input("> ").strip()
                if r in ["1", "3", "5"]:
                    self.play_match(int(r))
                else:
                    self.play_match(self.settings.best_of_default)
            elif choice == "3":
                self.show_stats()
            elif choice == "4":
                self.settings_menu()
            elif choice == "5":
                self.help_menu()
            elif choice == "6":
                self.stats.reset()
                print("Stats reset.")
                self.save_data()
            elif choice == "7":
                print(self.colored("\nThanks for playing!", Colors.HEADER))
                self.show_stats()
                break

# ---------------- Run ----------------
if __name__ == "__main__":
    game = RPSGame()
    game.startup()
