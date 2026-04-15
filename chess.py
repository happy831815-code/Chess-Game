import tkinter as tk
from tkinter import messagebox
import random

class ChessGame:
    def __init__(self, root, mode="pvp"):
        self.root = root
        self.mode = mode  # "pvp" or "ai"
        self.root.title("♟️ Chess Game")
        self.root.resizable(False, False)

        # === Header Frame (Top Controls) ===
        self.top_frame = tk.Frame(self.root)
        self.top_frame.pack(pady=10)

        self.status_label = tk.Label(self.top_frame, text="White's Turn", font=("Arial", 14, "bold"))
        self.status_label.pack(side="left", padx=10)

        tk.Button(self.top_frame, text="🔁 Restart", font=("Arial", 12),
                  command=self.restart_game).pack(side="right", padx=10)
        tk.Button(self.top_frame, text="❌ Exit", font=("Arial", 12),
                  command=self.exit_game).pack(side="right")

        # === Board Setup ===
        self.board_frame = tk.Frame(self.root)
        self.board_frame.pack()

        self.buttons = {}
        self.selected = None
        self.turn = "white"

        self.pieces = {
            "white": {"K": "♔", "Q": "♕", "R": "♖", "B": "♗", "N": "♘", "P": "♙"},
            "black": {"K": "♚", "Q": "♛", "R": "♜", "B": "♝", "N": "♞", "P": "♟"}
        }

        self.default_board = [
            ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
            ["bP"] * 8,
            [""] * 8,
            [""] * 8,
            [""] * 8,
            [""] * 8,
            ["wP"] * 8,
            ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]
        ]

        self.board = [row[:] for row in self.default_board]
        self.create_board()

    # === Create Board UI ===
    def create_board(self):
        for r in range(8):
            for c in range(8):
                color = "#EEEED2" if (r + c) % 2 == 0 else "#769656"
                btn = tk.Button(self.board_frame, text=self.get_piece_symbol(r, c),
                                font=("Arial", 24), width=3, height=1, bg=color,
                                command=lambda row=r, col=c: self.on_square_click(row, col))
                btn.grid(row=r, column=c)
                self.buttons[(r, c)] = btn

    def get_piece_symbol(self, r, c):
        piece = self.board[r][c]
        if not piece:
            return ""
        color = "white" if piece[0] == "w" else "black"
        return self.pieces[color][piece[1]]

    # === On Square Click ===
    def on_square_click(self, r, c):
        piece = self.board[r][c]
        if self.turn == "black" and self.mode == "ai":
            return  # Disable human clicks during AI move

        if self.selected:
            sr, sc = self.selected
            selected_piece = self.board[sr][sc]

            if (sr, sc) == (r, c):
                self.selected = None
                self.update_board()
                return

            if selected_piece and selected_piece[0] == self.turn[0]:
                if self.valid_move(sr, sc, r, c, selected_piece):
                    self.board[r][c] = selected_piece
                    self.board[sr][sc] = ""
                    self.selected = None
                    self.turn = "black" if self.turn == "white" else "white"
                    self.status_label.config(text=f"{self.turn.capitalize()}'s Turn")
                    self.update_board()

                    # AI move
                    if self.mode == "ai" and self.turn == "black":
                        self.root.after(700, self.ai_move)
                    return
                else:
                    messagebox.showinfo("Invalid Move", "That move isn't allowed.")
                    self.selected = None
            else:
                self.selected = None
        else:
            if piece and piece[0] == self.turn[0]:
                self.selected = (r, c)

        self.update_board()

    # === Update Board Display ===
    def update_board(self):
        for (r, c), btn in self.buttons.items():
            btn.config(text=self.get_piece_symbol(r, c))
            color = "#EEEED2" if (r + c) % 2 == 0 else "#769656"
            if self.selected == (r, c):
                color = "#BACA44"
            btn.config(bg=color)

    # === Movement Rules ===
    def valid_move(self, sr, sc, r, c, piece):
        if (sr, sc) == (r, c):
            return False
        target = self.board[r][c]
        if target and target[0] == piece[0]:
            return False

        ptype = piece[1]
        dr, dc = r - sr, c - sc

        if ptype == "P":
            direction = -1 if piece[0] == "w" else 1
            start_row = 6 if piece[0] == "w" else 1
            if dc == 0 and target == "":
                if r == sr + direction:
                    return True
                if sr == start_row and r == sr + 2 * direction and self.board[sr + direction][sc] == "":
                    return True
            elif abs(dc) == 1 and r == sr + direction and target:
                return True

        elif ptype == "R":
            if sr == r or sc == c:
                return self.path_clear(sr, sc, r, c)
        elif ptype == "B":
            if abs(dr) == abs(dc):
                return self.path_clear(sr, sc, r, c)
        elif ptype == "Q":
            if sr == r or sc == c or abs(dr) == abs(dc):
                return self.path_clear(sr, sc, r, c)
        elif ptype == "N":
            return (abs(dr), abs(dc)) in [(2, 1), (1, 2)]
        elif ptype == "K":
            return abs(dr) <= 1 and abs(dc) <= 1

        return False

    def path_clear(self, sr, sc, r, c):
        dr = (r - sr) // max(1, abs(r - sr)) if sr != r else 0
        dc = (c - sc) // max(1, abs(c - sc)) if sc != c else 0
        r += -dr
        c += -dc
        while (r, c) != (sr, sc):
            if self.board[r][c] != "":
                return False
            r -= dr
            c -= dc
        return True

    # === Simple AI Move ===
    def ai_move(self):
        moves = []
        for sr in range(8):
            for sc in range(8):
                piece = self.board[sr][sc]
                if piece and piece[0] == "b":
                    for r in range(8):
                        for c in range(8):
                            if self.valid_move(sr, sc, r, c, piece):
                                moves.append(((sr, sc), (r, c)))

        if not moves:
            messagebox.showinfo("Game Over", "AI has no moves. You win!")
            return
        (sr, sc), (r, c) = random.choice(moves)
        self.board[r][c] = self.board[sr][sc]
        self.board[sr][sc] = ""
        self.turn = "white"
        self.status_label.config(text="White's Turn")
        self.update_board()

    # === Restart Game ===
    def restart_game(self):
        answer = messagebox.askyesno("Restart Game", "Start a new game?")
        if answer:
            self.board = [row[:] for row in self.default_board]
            self.turn = "white"
            self.selected = None
            self.status_label.config(text="White's Turn")
            self.update_board()

    # === Exit Game ===
    def exit_game(self):
        answer = messagebox.askyesno("Exit Game", "Do you really want to quit?")
        if answer:
            self.root.destroy()


# === Menu Screen ===
def start_menu():
    def start_game(mode):
        menu_frame.destroy()
        ChessGame(root, mode)

    menu_frame = tk.Frame(root)
    menu_frame.pack(pady=100)

    tk.Label(menu_frame, text="♟️ Python Chess Game", font=("Arial", 22, "bold")).pack(pady=10)
    tk.Button(menu_frame, text="👥 Player vs Player", font=("Arial", 14), width=20,
              command=lambda: start_game("pvp")).pack(pady=10)
    tk.Button(menu_frame, text="🤖 Player vs AI", font=("Arial", 14), width=20,
              command=lambda: start_game("ai")).pack(pady=10)
    tk.Button(menu_frame, text="🔁 Restart Game", font=("Arial", 14), width=20,
              command=lambda: [menu_frame.destroy(), start_menu()]).pack(pady=10)
    tk.Button(menu_frame, text="❌ Exit", font=("Arial", 14), width=20,
              command=lambda: root.destroy()).pack(pady=10)


# === Run ===
if __name__ == "__main__":
    root = tk.Tk()
    start_menu()
    root.mainloop()