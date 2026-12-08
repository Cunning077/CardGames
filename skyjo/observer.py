"""
deck_dict = {
    0: {'number': -2, 'in_deck': 5},
    1: {'number': 0, 'in_deck': 15},
    2: {'number': -1, 'in_deck': 10},
    3: {'number': 1, 'in_deck': 10},
    4: {'number': 2, 'in_deck': 10},
    5: {'number': 3, 'in_deck': 10},
    6: {'number': 4, 'in_deck': 10},
    7: {'number': 5, 'in_deck': 10},
    8: {'number': 6, 'in_deck': 10},
    9: {'number': 7, 'in_deck': 10},
    10: {'number': 8, 'in_deck': 10},
    11: {'number': 9, 'in_deck': 10},
    12: {'number': 10, 'in_deck': 10},
    13: {'number': 11, 'in_deck': 10},
    14: {'number': 12, 'in_deck': 10}
}
"""

deck_dict = {
    0: {'number': -2, 'in_deck': 1},
    1: {'number': 0, 'in_deck': 4},
    2: {'number': -1, 'in_deck': 4},
    3: {'number': 1, 'in_deck': 4},
    4: {'number': 2, 'in_deck': 4},
    5: {'number': 3, 'in_deck': 4},
    6: {'number': 4, 'in_deck': 4},
    7: {'number': 5, 'in_deck': 4},
    8: {'number': 6, 'in_deck': 4},
    9: {'number': 7, 'in_deck': 4},
    10: {'number': 8, 'in_deck': 4},
    11: {'number': 9, 'in_deck': 4},
    12: {'number': 10, 'in_deck': 4},
    13: {'number': 11, 'in_deck': 4},
    14: {'number': 12, 'in_deck': 4}
}

number_to_key = {
    v['number']: k for k, v in deck_dict.items()
}

deck = []
keys = deck_dict.keys()
for key in keys:
    for _ in range(deck_dict[key]['in_deck']):
        deck.append(key)

class Observer:
    def __init__(self, players):
        self.leftover_deck = deck
        self.players = players

    def remove_a_card(self, card, caller):
        if isinstance(card, list):
            print(f'[{caller}]-Removing: {card[1]}, {self.leftover_deck.count(card[0])} in deck, {self.leftover_deck.count(card[0]) - 1} now in deck')
            self.leftover_deck.remove(card[0])  
        else:
            print(f'[{caller}]-Removing: {card}, {self.leftover_deck.count(number_to_key[card])} in deck, {self.leftover_deck[number_to_key[card]] - 1} now in deck')
            self.leftover_deck.remove(number_to_key[card])
  

    def print_deck(self):
        print(self.leftover_deck)

    def avg_card(self):
        self.avg_card_val = sum(
            deck_dict[card]['number']
            for card in self.leftover_deck
        ) / len(self.leftover_deck)


    def card_chance(self, card):
        if isinstance(card, list):
            curr_in_deck = self.leftover_deck.count(card[0])
        else:
            curr_in_deck = self.leftover_deck.count(number_to_key[card])
        chance = curr_in_deck / len(self.leftover_deck)
        return chance

    def row_card_chance(self, card, rows_to_fill):
        chances = []
        preserved_leftover = self.leftover_deck.copy()
        for i in range(rows_to_fill):
            if isinstance(card, list):
                if self.leftover_deck.count(card[0]) <= 0:
                    return -100
            else:
                if self.leftover_deck.count(number_to_key[card]) <= 0:
                    return -100
            card_chance = self.card_chance(card)
            self.remove_a_card(card, 'OBSERVER-C')
            chances.append(card_chance)
        self.leftover_deck = preserved_leftover
        probability = 1
        for chance in chances:
            probability *= chance
        return probability

    def determine_rows_to_fill(self, card, player):
        rows_to_fill = 2
        best_col = (6, 4) #(row, how many to fill)
        for col in range(4):
            for row in range(3):
                iteration = (row * 4) + col
                val = player.player_disp[iteration]
                if val == card[1]:
                    rows_to_fill -= 1
            if rows_to_fill < best_col[1]:
                best_col = (col, rows_to_fill)
        return best_col

    def chance_to_fill(self, card, player):
        best_col = self.determine_rows_to_fill(card, player)
        probability = self.row_card_chance(card, best_col[1])
        return probability, best_col

