import pygame
import random

# Define colors
BLACK    = (0, 0, 0)
WHITE    = (255, 255, 255)
RED      = (255, 0, 0)
YELLOW   = (255, 255, 0)

# CONSTANTS
WIDTH = 700
HEIGHT = 700
MARK_SIZE = 50

class Game:
    """Class to manage the game state."""
    def __init__(self):
        """Initialize game state."""
        self.status = 'playing'
        self.turn = 0  # Human (x) always starts
        self.players = ['x', 'o']  # x = human, o = AI
        self.selected_token = None
        self.jumping = False
        pygame.display.set_caption(f"{self.players[self.turn % 2]}'s turn")

        # Game board: 'x' = Player 1, 'o' = Player 2, '-' = Empty
        self.game_board = [
            ['x', '-', 'x', '-', 'x', '-', 'x', '-'],
            ['-', 'x', '-', 'x', '-', 'x', '-', 'x'],
            ['x', '-', 'x', '-', 'x', '-', 'x', '-'],
            ['-', '-', '-', '-', '-', '-', '-', '-'],
            ['-', '-', '-', '-', '-', '-', '-', '-'],
            ['-', 'o', '-', 'o', '-', 'o', '-', 'o'],
            ['o', '-', 'o', '-', 'o', '-', 'o', '-'],
            ['-', 'o', '-', 'o', '-', 'o', '-', 'o']
        ]

    def evaluate_click(self, mouse_pos):
        """Handle click events: select or move a piece (for human)."""
        if self.status == 'playing':
            row, column = get_clicked_row(mouse_pos), get_clicked_column(mouse_pos)
            
            if 0 <= row < 8 and 0 <= column < 8:  # Prevent index errors
                if self.selected_token:
                    valid, jump = self.is_valid_move(self.players[self.turn % 2], self.selected_token, row, column)
                    if valid:
                        self.play(self.players[self.turn % 2], self.selected_token, row, column, jump)
                    elif [row, column] == self.selected_token:
                        self.selected_token = None
                        if self.jumping:
                            self.jumping = False
                            self.next_turn()
                elif self.game_board[row][column].lower() == self.players[self.turn % 2]:
                    self.selected_token = [row, column]
        elif self.status == 'game over':
            self.__init__()

    def is_valid_move(self, player, token_location, to_row, to_col):
        """Check if move is valid."""
        from_row, from_col = token_location
        token_char = self.game_board[from_row][from_col]

        if self.game_board[to_row][to_col] != '-':
            return False, None

        # Normal move (one step diagonally)
        if (((token_char.isupper() and abs(from_row - to_row) == 1) or
             (player == 'x' and to_row - from_row == 1) or
             (player == 'o' and from_row - to_row == 1)) and abs(from_col - to_col) == 1) and not self.jumping:
            return True, None

        # Jump move (over opponent)
        if (((token_char.isupper() and abs(from_row - to_row) == 2) or
             (player == 'x' and to_row - from_row == 2) or
             (player == 'o' and from_row - to_row == 2)) and abs(from_col - to_col) == 2):
            jump_row = (to_row + from_row) // 2
            jump_col = (to_col + from_col) // 2
            if self.game_board[jump_row][jump_col].lower() not in [player, '-']:
                return True, [jump_row, jump_col]
        return False, None

    def play(self, player, token_location, to_row, to_col, jump):
        """Execute move and check for game status."""
        from_row, from_col = token_location
        token_char = self.game_board[from_row][from_col]

        self.game_board[to_row][to_col] = token_char
        self.game_board[from_row][from_col] = '-'

        # Promote to king
        if (player == 'x' and to_row == 7) or (player == 'o' and to_row == 0):
            self.game_board[to_row][to_col] = token_char.upper()

        if jump:
            self.game_board[jump[0]][jump[1]] = '-'
            self.selected_token = [to_row, to_col]
            self.jumping = True
        else:
            self.selected_token = None
            self.next_turn()

        winner = self.check_winner()
        if winner:
            pygame.display.set_caption(f"{winner} wins! Click to start again")
            self.status = 'game over'
        else:
            pygame.display.set_caption(f"{self.players[self.turn % 2]}'s turn")

    def next_turn(self):
        """Switch turn between players."""
        self.turn = (self.turn + 1) % 2
        pygame.display.set_caption(f"{self.players[self.turn]}'s turn")

    def check_winner(self):
        """Check if a player has won."""
        x_pieces = sum(row.count('x') + row.count('X') for row in self.game_board)
        o_pieces = sum(row.count('o') + row.count('O') for row in self.game_board)

        if x_pieces == 0:
            return 'o'
        if o_pieces == 0:
            return 'x'
        return None

    def get_all_valid_moves(self, player):
        """Return a list of all valid moves for the given player."""
        moves = []
        for r in range(8):
            for c in range(8):
                if self.game_board[r][c].lower() == player:
                    for rr in range(8):
                        for cc in range(8):
                            valid, jump = self.is_valid_move(player, [r, c], rr, cc)
                            if valid:
                                moves.append(([r, c], rr, cc, jump))
        return moves

    def ai_move(self):
        """Simple AI that makes a random valid move for 'o'."""
        moves = self.get_all_valid_moves('o')
        if not moves:
            return  # no moves available, game should end soon

        # Prefer jumps if available
        jump_moves = [m for m in moves if m[3] is not None]
        if jump_moves:
            move = random.choice(jump_moves)
        else:
            move = random.choice(moves)

        token_location, to_row, to_col, jump = move
        self.play('o', token_location, to_row, to_col, jump)

    def draw(self):
        """Draw the board and pieces."""
        for i in range(9):
            pygame.draw.line(screen, WHITE, [i * WIDTH / 8, 0], [i * WIDTH / 8, HEIGHT], 5)
            pygame.draw.line(screen, WHITE, [0, i * HEIGHT / 8], [WIDTH, i * HEIGHT / 8], 5)

        font = pygame.font.SysFont('Calibri', MARK_SIZE, False, False)
        for r in range(8):
            for c in range(8):
                mark = self.game_board[r][c]
                color = YELLOW if self.players[self.turn % 2] == mark.lower() else WHITE
                if self.selected_token and self.selected_token == [r, c]:
                    color = RED

                if mark != '-':
                    text = font.render(mark, True, color)
                    screen.blit(text, [(c + 0.5) * WIDTH / 8 - text.get_width() / 2,
                                       (r + 0.5) * HEIGHT / 8 - text.get_height() / 2])

# Helper functions
def get_clicked_column(mouse_pos):
    return mouse_pos[0] // (WIDTH // 8)

def get_clicked_row(mouse_pos):
    return mouse_pos[1] // (HEIGHT // 8)

# Start Pygame
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
game = Game()
clock = pygame.time.Clock()
done = False

# Game loop
while not done:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            done = True
        # Human clicks only if it's x's turn
        if event.type == pygame.MOUSEBUTTONDOWN and game.players[game.turn % 2] == 'x':
            game.evaluate_click(pygame.mouse.get_pos())

    # If it's AI's turn, let it play automatically
    if game.players[game.turn % 2] == 'o' and game.status == 'playing' and not game.jumping:
        game.ai_move()

    screen.fill(BLACK)
    game.draw()
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
