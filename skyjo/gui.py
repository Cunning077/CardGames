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
        self.render_menu_screen()
    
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
                card = self.players[self.current_player][0].player_disp[iteration]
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
        card = self.players[self.current_player][0].player_disp[iteration]
        label = self.card_widgets[(row, column)]['label']
        if card is not None:
            label.configure(text=str(card))
        else:
            label.configure(text='ERR')

    def render_win(self, winner, score):
        self.deck_frame.destroy()
        self.hand_frame.destroy()
        self.action_frame.destroy()
        self.card_widgets.clear()
        self.selected_card = None
        self.win_frame = ctk.CTkFrame(
            self, fg_color='#080C1C'
        )
        self.win_frame.grid(
            row=0, column=0, rowspan=3, sticky='nsew'
        )
        self.win_frame.grid_columnconfigure(0, weight=1)
        for row in range(5):
            self.win_frame.grid_rowconfigure(row, weight=1)
        win_title = add_label(
            self.win_frame, 0, 0, 'Game Complete', 40, 'center', sticky='s', pady=20, color='#FAcc15' 
        )
        winner_frame = ctk.CTkFrame(
            self.win_frame,
            fg_color='#0B1026',
            border_color='#30364A', border_width=2, corner_radius=20,
            width=500
        )
        winner_frame.grid(
            row=1, column=0, rowspan=3, sticky='ns', padx=30, pady=20
        )
        ctk.CTkLabel(
            winner_frame, text='Winner', font=('Consolas', 20),
            text_color='#94A3BB'
        ).pack(pady=(40, 10), padx=100)
        ctk.CTkLabel(
            winner_frame, text=str(winner), font=('Consolas', 48, 'bold'),
            text_color='#FFF'
        ).pack(pady=(0, 30))
        ctk.CTkFrame(
            winner_frame, height=2, fg_color='#30364A'
        ).pack(fill='x', padx=40, pady=15)
        ctk.CTkLabel(
            winner_frame, text='Final Score', font=('Consolas', 20),
            text_color='#94A3BB'
        ).pack(pady=(30, 5))
        ctk.CTkLabel(
            winner_frame, text=str(score), font=('Consolas', 90, 'bold'),
            text_color='#4ADE80'
        ).pack()
        ctk.CTkLabel(
            winner_frame, text='Point', font=('Consolas', 18), text_color='#94A3BB'
        ).pack(pady=(0, 40))
        ctk.CTkButton(
            self.win_frame, text='Exit Game', font=('Consolas', 20, 'bold'),
            width=250, height=50, fg_color='#0B1026', border_color='#30364A', border_width=2,
            hover_color='#1E293B', command=self.destroy
        ).grid(row=4, column=0, sticky='n', pady=20)

    def render_menu_screen(self):
        self.num_players = None
        self.player_type = []

        self.grid_rowconfigure(0, weight=1, uniform='area')
        self.grid_rowconfigure(1, weight=3, uniform='area')
        self.grid_columnconfigure(0, weight=1)

        self.header_frame = ctk.CTkFrame(self, fg_color='transparent')
        self.content_frame = ctk.CTkFrame(self, fg_color='transparent')

        self.header_frame.grid(row=0, column=0, sticky='nsew')
        self.content_frame.grid(row=1, column=0, sticky='nsew')

        self.header_frame.grid_rowconfigure(0, weight=1)
        self.header_frame.grid_rowconfigure(1, weight=1)
        self.header_frame.grid_columnconfigure(0, weight=1)

        header = add_label(
            self.header_frame, 0, 0, 'Menu',
            40, 'center', sticky='s', weight='bold'
        )

        sub_header = add_label(
            self.header_frame, 1, 0, 'Select Game Settings',
            20, 'center', sticky='n'
        )

        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

        self.content = ctk.CTkFrame(
            self.content_frame,
            fg_color='#080C1C',
            border_color='#30364A',
            border_width=2
        )

        self.content.grid(
            row=0, column=0, sticky='nsew',
            padx=50, pady=20
        )

        for row in range(5):
            self.content.grid_rowconfigure(row, weight=1)

        self.content.grid_columnconfigure(0, weight=1)

        players_title = add_label(
            self.content, 0, 0, 'Choose # Of Players',
            24, 'center', weight='bold'
        )

        # Player selection frame
        self.num_players_frame = ctk.CTkFrame(
            self.content, fg_color='#0B1026'
        )

        self.num_players_frame.grid(
            row=1, column=0, sticky='nsew', padx=30
        )

        self.num_players_frame.grid_rowconfigure(0, weight=1)

        for col in range(4):
            self.num_players_frame.grid_columnconfigure(
                col, weight=1, uniform='tiles'
            )

            tile, label, set_select = create_tile(
                self.num_players_frame,
                col + 1,
                col,
                0,
                col,
                lambda r, c, n=col + 1: self.set_num_players(n)
            )
        type_label = add_label(
            self.content, 2, 0, 'Select Computer Player',
            42, 'center', weight='bold'
        )
        self.type_frame = ctk.CTkFrame(
            self.content, fg_color='#0B1026'
        )

        self.type_frame.grid(
            row=1, column=0, sticky='nsew', padx=30
        )

        self.type_frame.grid_rowconfigure(0, weight=1)
        for col in range(self.num_players):
            self.type_frame.grid_columnconfigure(
                col, weight=1, uniform='tiles'
            )
            tile, label, set_select = create_tile(
                    self.type_frame, col+1, col, 0, col, lambda r, c n=col: self.set_type(n) 
                    )
            

    def set_num_players(self, n):
        self.num_players = n


        
