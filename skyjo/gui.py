from random import uniform
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

def add_label(frame, row, column, text, font_size, direction, anchor='center', sticky='', weight='normal', columnspan=1, rowspan=1, pady=0, padx=5, color='#FFFFFF', fg_color=None, wraplength=700):
    font = ctk.CTkFont(family='Consolas', size=font_size, weight=weight)
    label = ctk.CTkLabel(frame, text=text, font=font, wraplength=wraplength, justify=direction, anchor=anchor, text_color=color, fg_color=fg_color)
    label.grid(row=row, rowspan=rowspan, column=column, columnspan=columnspan, padx=padx, pady=pady, sticky=sticky)
    return label



def create_tile(frame, card_num, iteration, row, column, on_select, header=None):
    tile = ctk.CTkFrame(
        frame, fg_color='#0B1026', border_color='#30364A',
        border_width=2, corner_radius=12
    )
    tile.grid(
        row=row, column=column,
        padx=10, pady=10, sticky='nsew'
    )
    tile.grid_columnconfigure(0, weight=1)
    tile.grid_rowconfigure(0, weight=1)
    header = add_label(tile, 0, 0, header, 14, 'left', padx=9, pady=9, sticky='nw')
    number_label = add_label(tile, 0, 0, str(card_num), 48, 'center', padx=20, pady=15)

    def on_enter(event):
        tile.configure(
            fg_color='#151B35',
            border_color='#30366A'
        )

    def on_leave(event):
        x, y = tile.winfo_pointerxy()

        inside = (
            tile.winfo_rootx() <= x
            < tile.winfo_rootx() + tile.winfo_width()
            and
            tile.winfo_rooty() <= y
            < tile.winfo_rooty() + tile.winfo_height()
        )

        if not inside:
            tile.configure(
                fg_color="#0B1026",
                border_color="#30364A"
            )

    def on_click(event):
        if on_select is not None:
            on_select(row, column)

    def set_on_select(new_callback):
        nonlocal on_select
        on_select = new_callback

    for widget in [tile, *tile.winfo_children()]:

        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)
        widget.bind("<Button-1>", on_click)

    return tile, number_label, set_on_select


class GameGUI(ctk.CTk):
    def __init__(self, players):
        super().__init__()
        self.title('SkyJo')
        self.geometry('2000x1400')
        self.players = players
        self.selected_card = None
        self.card_widgets = {}
        self.current_player = 0
        self.render_game()
    
    def render_game(self):
        self.grid_rowconfigure(0, weight=3, uniform='area')
        self.grid_rowconfigure(1, weight=5, uniform='area')
        self.grid_rowconfigure(2, weight=2, uniform='area')
        self.grid_columnconfigure(0, weight=1)
        self.deck_frame = ctk.CTkFrame(self, fg_color='transparent')
        self.hand_frame = ctk.CTkFrame(self, fg_color='transparent')
        self.action_frame = ctk.CTkFrame(self, fg_color='transparent')
        self.deck_frame.grid(row=0, column=0, sticky='nsew')
        self.hand_frame.grid(row=1, column=0, sticky='nsew')
        self.action_frame.grid(row=2, column=0, sticky='nsew')
        self.render_deck()
        self.render_hand()
        self.render_actions()

    def render_hand(self):
        for row in range(3):
            self.hand_frame.grid_rowconfigure(
                row, weight=1, uniform='card'
            )
        for col in range(4):
            self.hand_frame.grid_columnconfigure(
                col, weight=1, uniform='card'
            )
        for row in range(3):
            for col in range(4):
                iteration = row * 4 + col
                card = self.players[self.current_player].player_disp[iteration]
                tile, label, set_select = create_tile(
                    self.hand_frame, card, iteration,
                    row, col, self.select_card
                )
                self.card_widgets[(row, col)] = {
                    'tile': tile,
                    'label': label,
                    'command': set_select
                }

    def select_card(self, row, col):
        if self.selected_card is not None:
            previous = self.card_widgets[self.selected_card]
            previous['tile'].configure(
                border_color='#30364A'
            )
        self.selected_card = (row, col)
        self.card_widgets[(row, col)]['title'].configure(
            border_color='#30366A'
        )

    def render_deck(self):
        self.deck_frame.grid_columnconfigure(
            (0, 1), weight=1
        )
        self.deck_frame.grid_rowconfigure(
            0, weight=1
        )
        self.deck_card, self.deck_label, self.deck_command = create_tile(
            self.deck_frame, '?',
            0, 0, 0, None, header='Deck'
        )
        self.discard_card, self.discard_label, self.discard_command = create_tile(
            self.deck_frame, 'X',
            1, 0, 1, None, header='Discards'
        )

    def render_actions(self):
        self.action_frame.grid_columnconfigure(
            (0, 1, 2), weight=1
        )
        self.action_frame.grid_rowconfigure((0, 1), weight=1)
        self.player_label = add_label(
            self.action_frame, 0, 1, 'PlaceHolder', 30, 'center', weight='bold'
        )
        self.draw_button = ctk.CTkButton(
            self.action_frame, text='Draw A Card', height=45, state='disabled'
        )
        self.draw_button.grid(row=1, column=0, padx=15)
        self.discard_button = ctk.CTkButton(
            self.action_frame, text='Take Discard', height=45, state='disabled'
        )
        self.discard_button.grid(row=1, column=2, padx=15)

    def update_card(self, row, column):
        iteration = row * 4 + column
        card = self.players[self.current_player].player_disp[iteration]
        label = self.card_widgets[(row, column)]['label']
        if card is not None:
            label.configure(text=str(card))
        else:
            label.configure(text='ERR')


