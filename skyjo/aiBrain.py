import numpy as np
from collections import Counter

class CompBrain:
    def __init__(self, observer, comp_hand):
        self.comp_hand = comp_hand #the display version
        self.observer = observer
        self.leftover_deck = None
        self.col_map = {}

    def get_leftover_deck(self):
        self.leftover_deck = self.observer.leftover_deck

    def score_hand(self):
        total_score = 0
        for col in range(4):
            a,b,c = (
                self.comp_hand[col],
                self.comp_hand[4 + col],
                self.comp_hand[8 + col]
            )
            if a == b == c and a != '?':
                continue
            else:
                total_score += sum(
                    self.observer.avg_card_val if x == '?' else x
                    for x in (a,b,c)
                )
        return total_score
                
    def calculate_ev(self, chance, value):
        ev = chance * value
        return ev

    def compare_cards(self, card1, card2):
        ev1 = self.calculate_ev(card1[0], card1[1])
        ev2 = self.calculate_ev(card2[0], card2[1])
        print(f'ev1: {ev1} ev2: {ev2}')
        if ev1 > ev2:
            return True
        return False

    def compare_cards2(self, card1, card2):
        ev1 = self.calculate_ev(card1[0], card1[1])
        ev2 = self.calculate_ev(card2[0], card2[1])
        print(f'ev1: {ev1} ev2: {ev2}')
        if ev1 < ev2:
            return True
        return False

    def cat_cols(self):
        scores = []
        for col in range(4):
            self.col_map[col] = {}
            a, b, c = (
                self.comp_hand[col],
                self.comp_hand[4 + col],
                self.comp_hand[8 + col]
            )
            if a == b == c and a != '?':
                self.col_map[col]['header'] = 'match'
                continue
            counts = Counter(c for c in [a,b,c] if c != '?')
            self.col_map[col]['is_replace'] = True
            if counts:
                card, matches = counts.most_common(1)[0]
                if matches > 1:
                    self.col_map[col]['is_replace'] = False
                    probability = self.observer.row_card_chance(card, 3 - matches)
                    self.col_map[col]['counts'] = [card, matches]
                    self.col_map[col]['prob_to_fill'] = probability
            total_score = sum(
                self.observer.avg_card_val if x == '?' else x
                for x in (a,b,c)
            )
            scores.append(total_score)
            unknown_count = (a, b, c).count('?')
            self.col_map[col]['unknown'] = unknown_count
        sorted_scores = np.argsort(scores)
        self.col_map['sorted_columns'] = sorted_scores
        print(self.col_map)

    def choose_row(self, card, col):
        a, b, c = (
            self.comp_hand[0 + col],
            self.comp_hand[4 + col],
            self.comp_hand[8 + col]
        )
        best = (-1, None)
        for i, num in enumerate([a,b,c]):
            if num == card[1]:
                continue
            if num == '?':
                num = self.observer.avg_card_val
            change = num - card[1]
            if change > best[0]:
                best = (num, i)
        res = (best[1], col)
        return res

    def get_cards_by_col(self, col):
        a,b,c = (
            self.comp_hand[0 + col],
            self.comp_hand[4 + col],
            self.comp_hand[8 + col]
        )
        a,b,c = (
            self.observer.avg_card_val if a == '?' else a,
            self.observer.avg_card_val if b == '?' else b,
            self.observer.avg_card_val if c == '?' else c,
        )
        return [a,b,c]

    def choose_cords(self, card):
        print('this')
        res = None
        if card[1] <= 2:
            print('a')
            #attempt to place it in lowest column if cant look for column with alot of ?

            for col in range(4):
                if self.col_map[col]['unknown'] >= 2:
                    cards = self.get_cards_by_col(col)
                    for i, card in enumerate(cards):
                        if card == self.observer.avg_card_val:
                            res = (i, col)
                if not res:
                    if self.col_map[col]['is_replace']:
                        cards = self.get_cards_by_col(col)
                        highest = max(range(3), key=lambda row: cards[row])
                        if cards[highest] <= card[1]:
                            continue
                        res = (highest, col)
        if not res:
            changes = []
            for col in range(4):
                card_match = 13
                if not self.col_map[col]['is_replace']:
                    card_match = self.col_map[col]['counts'][1]
                print(card_match)
                cards = self.get_cards_by_col(col)
                local_change = []
                for i, c in enumerate(cards):
                    if c == card_match:
                        continue
                    else:
                        change = c - card[1]
                        pack = [(i, col), change]
                        local_change.append(pack)
                best = max(range(3), key=lambda row: local_change[row][1])
                changes.append(local_change[best])
            best = max(range(len(changes)), key=lambda i: changes[i][1])
            res = (changes[best][0])
        return res


    def start_turn(self, discard, player):
        self.comp_hand = player.player_disp
        self.get_leftover_deck()
        self.observer.avg_card()
        self.cat_cols()
        if discard:
            chance, best_col = self.observer.chance_to_fill(discard, player)
            print(f'Avg card: {self.observer.avg_card_val}')
            print(f'bestcol: {best_col}')
            if best_col[1] == 2:
                choice = self.compare_cards2(
                    [1, discard[1]], [1, self.observer.avg_card_val]
                )
            else:
                choice = self.compare_cards(
                    [chance, discard[1] * 3], [discard[1] - self.observer.avg_card_val]
                )
            if choice:
                if best_col[1] == 2: #best row isnt due to matches
                    cords = self.choose_cords(discard)
                    print(cords)
                else:
                    cords = self.choose_row(discard, best_col[0])
                    print(cords)

            else:
                print('Draw a Card')
            curr_est_score = self.score_hand()

        
