

class GameOrchestrator:
    def __init__(self, deck, players, obs, computer):
        self.deck = deck
        self.players = players
        self.obs = obs
        self.computer = computer
        self.current_player = 0
        self.player_started = 0
        self.gui = None
        self.drawn_card = None
        self.held_discard = None
        self.player_ended = None

    def start_turn(self): 
        if self.player_started > len(self.players) - 1:
            print('-------')
            player = self.players[self.current_player]
            self.gui.player_label.configure(text=player.player_name)
            self.gui.draw_button.configure(state='normal', command=lambda: self.draw_card(None, None))
            self.gui.deck_command(self.draw_card)
            self.gui.discard_button.configure(state='normal', command=lambda: self.take_discard(None, None))
            self.gui.discard_command(self.take_discard)
            print('turned on')
            self.set_hand_command(self.flip_card, 'flip')
            self.computer.start_turn(self.deck.show_disp_discard(), player)

        else:
            player = self.players[self.player_started]
            self.gui.player_label.configure(text=player.player_name)
            self.flipped_cards = 0
            self.set_hand_command(self.start_flip, 'flip')

    def draw_card(self, row, col):
        self.drawn_card = self.deck.draw_card()
        self.obs.remove_a_card(self.drawn_card, 'DRAW')
        self.obs.chance_to_fill(self.drawn_card, self.players[self.current_player])
        self.gui.deck_label.configure(text=self.drawn_card[1])
        self.set_hand_command(self.replace_card_with_drawn, 'draw')
        self.disable_actions()
        self.gui.discard_button.configure(
            text='Discard Card', command=lambda: self.discard_drawn_card(None, None), state='normal'
        )
        self.gui.discard_command(self.discard_drawn_card)


    def discard_drawn_card(self, row, col):
        self.deck.add_to_discard(self.drawn_card)
        self.update_discard()
        self.reset_draw_deck()
        self.set_hand_command(self.flip_card, 'flip')

    def replace_card_with_drawn(self, row, column):
        player = self.players[self.current_player]
        player.replace_card(self.deck, self.drawn_card, [row, column])
        self.update_discard()
        self.reset_draw_deck()
        self.drawn_card = None
        self.gui.deck_label.configure(text='?')
        self.gui.update_card(row, column)
        self.end_turn()

    def take_discard(self, row, col):
        discard_card = self.deck.show_discard()
        print(discard_card)
        if discard_card:
            print('taking discard')
            self.update_discard()
            self.held_discard = discard_card
            self.set_hand_command(self.replace_card_with_discard, 'discard')
            self.disable_actions()

    def replace_card_with_discard(self, row, column):
        player = self.players[self.current_player]
        print(self.held_discard)
        player.replace_card(self.deck, self.held_discard, [row, column])
        self.update_discard()
        self.gui.update_card(row, column)
        self.end_turn()

    def flip_card(self, row, column):
        player = self.players[self.current_player]
        card = player.flip_card([row, column])
        self.obs.remove_a_card(card, 'FLIP')
        self.gui.update_card(row, column)
        self.end_turn()

    def start_flip(self, row, column):
        player = self.players[self.current_player]
        card = player.flip_card([row, column])
        self.obs.remove_a_card(card, 'START_FLIP')
        self.gui.update_card(row, column)
        self.flipped_cards += 1
        if self.flipped_cards == 2:
            self.player_started += 1
            self.current_player = (self.current_player + 1) % len(self.players)
            self.gui.current_player = self.current_player
            self.gui.render_hand()
            self.start_turn()


    def disable_actions(self):
        self.gui.draw_button.configure(state='disabled')
        self.gui.deck_command(None)
        self.gui.discard_button.configure(state='disabled')
        self.gui.discard_command(None)

    def update_discard(self):
        disp_discard = self.deck.show_disp_discard()
        if disp_discard:
            self.gui.discard_label.configure(text=disp_discard[1])
        else:
            self.gui.discard_label.configure(text='X')

    def reset_draw_deck(self):
        self.gui.deck_label.configure(text='?')
            

    def set_hand_command(self, command, caller):
        player = self.players[self.current_player]
        for row in range(3):
            for col in range(4):
                iteration = row * 4 + col
                set_command = self.gui.card_widgets[(row, col)]['command']
                if caller == 'flip' and player.player_disp[iteration] != '?':
                    set_command(None)
                else:
                    set_command(command)

    def end_turn(self):
        if self.player_ended is None:
            player = self.players[self.current_player]
            cond = player.check_end()
            if cond:
                self.player_ended = self.current_player
                print('player ended')
                player.score_hand()
            self.current_player = (self.current_player + 1) % len(self.players)
            if self.current_player == self.player_ended:
                print('ended')
                self.gui.destroy()
            self.gui.current_player = self.current_player
            self.gui.render_hand()
            self.start_turn()
        else:
            if self.current_player == self.player_ended:
                print('ended')
                self.gui.destroy()
            else:
                print('not yet')
                player = self.players[self.current_player]
                player.score_hand()
                print(player.total_score)
                self.current_player = (self.current_player + 1) % len(self.players)
                self.gui.current_player = self.current_player
                self.gui.render_hand()
                self.start_turn()

