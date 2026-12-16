import numpy as np
import textwrap

from deck import Deck

class Player:
    def __init__(self, player_name):
        self.player_name = player_name
        self.player_hand = np.array([
            [None, None, None, None],
            [None, None, None, None],
            [None, None, None, None]
        ])
        self.player_disp = [
            '?', '?', '?', '?',
            '?', '?', '?', '?',
            '?', '?', '?', '?'
        ]

    def show_display(self):
        pd = self.player_disp
        text = textwrap.dedent(f"""
            {pd[0]}|{pd[1]}|{pd[2]}|{pd[3]}
            {pd[4]}|{pd[5]}|{pd[6]}|{pd[7]}
            {pd[8]}|{pd[9]}|{pd[10]}|{pd[11]}
        """)
        print(text)

    def flip_card(self, cords):
        row, col = cords
        card_num = self.player_hand[row, col][1]
        i = (row * 4) + col
        self.player_disp[i] = card_num
        return self.player_hand[row, col]

    def replace_card(self, deck, card, cords):
        row, col = cords
        replaced_card = self.player_hand[row, col].copy()
        deck.add_to_discard(replaced_card)
        self.player_hand[row, col] = card
        i = (row * 4) + col
        prev_disp = self.player_disp[i]
        self.player_disp[i] = card[1]
        if prev_disp == '?':
            return replaced_card
        return None


    def print_playerHand(self):
        print(self.player_hand)

    def score_hand(self):
        self.total_score = 0
        for col in range(4):
            a, b, c = self.player_hand[:, col]
            if a[1] == b[1] == c[1]:
                continue
            else:
                self.total_score += a[1] + b[1] + c[1]

    def check_end(self):
        for i in range(12):
            if self.player_disp[i] == '?':
                return False
        return True

        
def set_hands(deck, players):
    for x in range(4):
        for y in range(3):
            for player in players:
                card = deck.draw_card()
                p = player[0]
                p.player_hand[y, x] = card
