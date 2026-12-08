import random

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

class Deck:
    def __init__(self):
        self.deck = []
        self.discards = []
        keys = deck_dict.keys()
        for key in keys:
            for _ in range(deck_dict[key]['in_deck']):
                self.deck.append(key)
        random.shuffle(self.deck)
    
    def draw_card(self):
        if self.deck:
            card_id = self.deck.pop()
        else:
            self.deck = self.discards
            random.shuffle(self.deck)
            card_id = self.deck.pop()
        return [card_id, deck_dict[card_id]['number']]

    def add_to_discard(self, card):
        self.discards.append(card[0])

    def show_discard(self):
        if self.discards:
            card_id = self.discards.pop()
            return [card_id, deck_dict[card_id]['number']]
        else:
            return None

    def show_disp_discard(self):
        if self.discards:
            card_id = self.discards[-1]
            return [ card_id, deck_dict[card_id]['number']]
        return None

    def print_state(self):
        print(f'Current Deck: {self.deck}')
        print(f'Current Discard: {self.discards}')
