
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
            #Check what type the player is 
            player_list = self.players[self.current_player]
            player = player_list[0]
            player_type = player_list[1]
            if player_type == 'comp':
                self.gui.player_label.configure(text=player.player_name)
                self.disable_actions()
                self.take_comp_turn(player) 

            if player_type == 'player':
                self.gui.player_label.configure(text=player.player_name)
                self.gui.draw_button.configure(state='normal', command=lambda: self.draw_card(None, None))
                self.gui.deck_command(self.draw_card)
                self.gui.discard_button.configure(state='normal', command=lambda: self.take_discard(None, None))
                self.gui.discard_command(self.take_discard)
                self.set_hand_command(self.flip_card, 'flip')


        else:
            #default to flip row 0 col 1 and 2 cards on comp
            print('t')
            player_list = self.players[self.current_player]
            player = player_list[0]
            player_type = player_list[1]
            if player_type == 'comp':
                print('test')
                self.gui.after(2000, lambda: self.comp_flip(player, 0, 0))
                self.gui.after(2000, lambda: self.comp_flip(player, 0, 1)) 
                self.gui.after(2000, self.end_comp_flip)
            if player_type == 'player':
                self.gui.player_label.configure(text=player.player_name)
                self.flipped_cards = 0
                self.set_hand_command(self.start_flip, 'flip')

    def draw_card(self, row, col):
        self.drawn_card = self.deck.draw_card()
        self.obs.remove_a_card(self.drawn_card, 'DRAW')
        self.gui.deck_label.configure(text=self.drawn_card[1])
        self.set_hand_command(self.replace_card_with_drawn, 'draw')
        self.disable_actions()
        self.gui.discard_button.configure(
            text='Discard Card', command=lambda: self.discard_drawn_card(None, None), state='normal'
        )
        self.gui.discard_command(self.discard_drawn_card)

    def take_comp_turn(self, player):
        choice, cords = self.computer.start_turn(self.deck.show_disp_discard(), player)
        match choice:
            case 'discard':
                discard_card = self.deck.show_discard()
                if discard_card:
                    print('discard')
                    print(f'discard cords: {cords}')
                    row, column = cords[0], cords[1]
                    self.update_discard()
                    self.held_discard = discard_card
                    replaced_card = player.replace_card(self.deck, self.held_discard, [row, column])
                    print(self.deck.discards)
                    if replaced_card:
                        self.obs.remove_a_card(replaced_card, 'REPLACED_CARD')
                    self.update_discard()
                    self.reset_draw_deck()
                    self.drawn_card = None
                    self.gui.update_card(row, column)
                    self.gui.after(4000, self.end_turn)
            case 'draw':
                print('looking at draw')
                self.drawn_card = self.deck.draw_card()
                self.obs.remove_a_card(self.drawn_card, 'DRAW')
                self.gui.deck_label.configure(text=self.drawn_card[1])
                choice, cords = self.computer.check_draw(self.drawn_card, player)
        match choice:
            case 'draw':
                print('taking draw')
                print(f'Draw cords: {cords}')
                if cords != 'ERR':
                    row, column = cords[0], cords[1]
                    player.replace_card(self.deck, self.drawn_card, [row, column])
                    print(self.deck.discards)
                    replaced_card = self.deck.show_disp_discard()
                    if replaced_card:
                        self.obs.remove_a_card(replaced_card, 'REPLACED_CARD')
                    self.reset_draw_deck()
                    self.drawn_card = None
                    self.gui.deck_label.configure(text='?')
                    self.gui.update_card(row, column)
                    self.gui.after(4000, self.end_turn)
                else:
                    self.deck.add_to_discard(self.drawn_card)
                    self.update_discard()
                    self.reset_draw_deck()
                    self.drawn_card = None
                    cords = self.computer.decide_flip(player)
                    print(f'flip cords: {cords}')
                    row, column = cords[0], cords[1]
                    cords = self.computer.decide_flip(player)
                    card = player.flip_card([row, column])
                    self.obs.remove_a_card(card, 'COMP_FLIP')
                    self.gui.update_card(row, column)
                    self.gui.after(4000, self.end_turn)


            case 'flip':
                print('flip')
                self.deck.add_to_discard(self.drawn_card)
                self.update_discard()
                self.reset_draw_deck()
                self.drawn_card = None
                cords = self.computer.decide_flip(player)
                print(f'flip cords: {cords}')
                row, column = cords[0], cords[1]
                cords = self.computer.decide_flip(player)
                card = player.flip_card([row, column])
                self.obs.remove_a_card(card, 'COMP_FLIP')
                self.gui.update_card(row, column)
                self.gui.after(4000, self.end_turn)

    def discard_drawn_card(self, row, col):
        self.deck.add_to_discard(self.drawn_card)
        self.drawn_card = None
        self.update_discard()
        self.reset_draw_deck()
        self.set_hand_command(self.flip_card, 'flip')

    def replace_card_with_drawn(self, row, column):
        player = self.players[self.current_player][0]
        replaced_card = player.replace_card(self.deck, self.drawn_card, [row, column])
        if replaced_card:
            self.obs.remove_a_card(replaced_card, 'REPLACED_CARD')
        self.update_discard()
        self.reset_draw_deck()
        self.drawn_card = None
        self.gui.deck_label.configure(text='?')
        self.gui.update_card(row, column)
        self.gui.after(4000, self.end_turn)

    def take_discard(self, row, col):
        discard_card = self.deck.show_discard()
        if discard_card:
            print('taking discard')
            self.update_discard()
            self.held_discard = discard_card
            self.set_hand_command(self.replace_card_with_discard, 'discard')
            self.disable_actions()

    def replace_card_with_discard(self, row, column):
        player = self.players[self.current_player][0]
        print(self.held_discard)
        replaced_card = player.replace_card(self.deck, self.held_discard, [row, column])
        if replaced_card:
            self.obs.remove_a_card(replaced_card, 'REPLACED_CARD')
        self.update_discard()
        self.gui.update_card(row, column)
        self.gui.after(4000, self.end_turn)

    def flip_card(self, row, column):
        player = self.players[self.current_player][0]
        card = player.flip_card([row, column])
        self.obs.remove_a_card(card, 'FLIP')
        self.gui.update_card(row, column)
        self.gui.after(4000, self.end_turn)

    def start_flip(self, row, column):
        player = self.players[self.current_player][0]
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

    def comp_flip(self, player, row, column):
        card = player.flip_card([row, column])
        self.obs.remove_a_card(card, 'COMP_FLIP')
        self.gui.update_card(row, column)

    def end_comp_flip(self):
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
        player = self.players[self.current_player][0]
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
            player = self.players[self.current_player][0]
            cond = player.check_end()
            if cond:
                self.player_ended = self.current_player
                print('player ended')
                player.score_hand()
            self.current_player = (self.current_player + 1) % len(self.players)
            if self.current_player == self.player_ended:
                winner_pack = self.find_winner()
                print('ended')
                self.gui.render_win(winner_pack[1], winner_pack[0])
            self.gui.current_player = self.current_player
            self.gui.render_hand()
            self.start_turn()
        else:
            player = self.players[self.current_player][0]
            player.score_hand()
            next_player = (self.current_player + 1) % len(self.players)
            if next_player == self.player_ended:
                winner_pack = self.find_winner()
                print('ended')
                self.gui.render_win(winner_pack[1], winner_pack[0])
            else:
                print('not yet')
                self.current_player = (self.current_player + 1) % len(self.players)
                self.gui.current_player = self.current_player
                self.gui.render_hand()
                self.start_turn()
    
    def find_winner(self):
        best_score = (500, None) #1st is score 2nd is player name
        for player in self.players:
            if player[0].total_score < best_score[0]:
                best_score = (player[0].total_score, player[0].player_name)
        return best_score

class FastGame:
    def __init__(self, deck, players, obs, computer, control_model):
        self.deck = deck
        self.players = players
        self.obs = obs
        self.computer = computer
        self.cm = control_model
        self.current_player = 0
        self.player_started = 0
        self.drawn_card = None
        self.held_discard = None
        self.player_ended = None

    def game_loop(self):
        if self.player_started > len(self.players) - 1:
            player_list = self.players[self.current_player]
            player = player_list[0]
            player_type = player_list[1]
            if player_type == 'comp':
                print(player.player_name)
                self.take_comp_turn(player)
            elif player_type == 'sim_player':
                print(player.player_name)
                self.take_sim_turn(player)
        else:
            player_list = self.players[self.current_player]
            player = player_list[0]
            player_type = player_list[1]
            print(player.player_name)
            if player_type == 'comp':
                self.comp_flip(player, 0, 0)
                self.comp_flip(player, 0, 1)
                self.end_comp_flip()
            elif player_type == 'player':
                self.flipped_cards = 0
                self.sim_flip

    def take_comp_turn(self):
        choice, cords = self.computer.start_turn(self.deck.show_disp_discard(), player)
        match choice:
            case 'discard':
                row, column = cords[0] cords[1]
                self.update_discard()
                self.held_discard = discard_card
                replaced_card = player.replace_card(self.deck, self.held_discard, [row, column])
                if replaced_card:
                    self.obs.remove_a_card(replaced_card, 'REPLACED_CARD')
                self.update_discard()
                self.reset_draw_deck()
                self.drawn_card = None
            case 'draw':
                self.drawn_card = self.deck.drawn_card()
                self.obs.remove_a_card(self.drawn_card, 'DRAW')
                choice, cords = self.computer.check_draw(self.drawn_card, player)
        match choice:
            case 'draw':
                if cords != 'ERR':
                    row, column = cords[0], cords[1]
                    player.replace_card(self.deck, self.drawn_card, [row, column])
                    replaced_card = self.deck.show_disp_discard()
                    if replaced_card:
                        self.obs.remove_a_card(replaced_card, 'REPLACED_CARD')
                    self.reset_draw_deck
                    self.drawn_card


