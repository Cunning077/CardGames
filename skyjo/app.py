from deck import Deck
from player import Player, set_hands
from gui import GameGUI
from gameorch import GameOrchestrator
from observer import Observer
from aiBrain import CompBrain


def main():
    deck = Deck()
    player1 = Player('Player1')
    player2 = Player('Player2')
    #player3 = Player('Player3')
    #player4 = Player('Player4')
    players = [[player1, 'comp'], [player2, 'player']]
    set_hands(deck, players)
    obs = Observer(players)
    computer = CompBrain(obs, player1.player_disp.copy())
    game = GameOrchestrator(deck, players, obs, computer)
    app = GameGUI(players)
    game.gui = app
    game.start_turn()
    app.mainloop()

if __name__ == '__main__':
    main()

"""
deck = Deck()
player1 = Player('Player1')
players = [player1]
set_hands(deck, [player1])
while True:
    for player in players:
        print(f'{player.player_name} - Hand')
        player.show_display()
        discard_card = deck.show_discard()
        if discard_card:
            print(f'Top Discard Card: {discard_card[1]}')
            choice = input('Would you like to take top discard(1) or draw from deck(2): ')
            if choice == '1':
                str_cord = input('What card [row, column]: ')
                row, col = map(int, str_cord.split(','))
                player.replace_card(deck, discard_card, [row, col])
                continue
        else:
            print('No Discards')
       
        drawn_card = deck.draw_card()
        print(f'Drawn Card: {drawn_card[1]}')
        choice = input('Do you want to flip(1) or take drawn card(2): ')
        match choice:
            case '1':
                str_cord = input('What card [row, column]: ')
                row, col = map(int, str_cord.split(','))
                player.flip_card([row, col])
                deck.add_to_discard(drawn_card)
            case '2':
                str_cord = input('What card [row, column]: ')
                row, col = map(int, str_cord.split(','))
                player.replace_card(deck, drawn_card, [row, col])
        player.show_display()
"""


