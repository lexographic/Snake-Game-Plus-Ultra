#!/usr/bin/env python3
"""
PROMPT SNAKE 🐍✨
Collect AI concepts, avoid bugs, level up your skills!
"""

import curses
import random
import time
from collections import deque

# AI concepts to collect
AI_CONCEPTS = [
    "💡", "🎯", "🔍", "⚡", "🧠", "✨", "🚀", "💫",
    "🎨", "🔥", "💎", "🌟", "🎪", "🎭", "🎸", "🎲"
]

BUGS = ["🐛", "🪲", "🐞"]

class PromptSnake:
    def __init__(self):
        self.score = 0
        self.high_score = 0
        self.level = 1
        self.speed = 150  # milliseconds

    def setup_colors(self):
        """Initialize color pairs"""
        curses.start_color()
        curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)   # Snake
        curses.init_pair(2, curses.COLOR_YELLOW, curses.COLOR_BLACK)  # Food
        curses.init_pair(3, curses.COLOR_RED, curses.COLOR_BLACK)     # Bugs
        curses.init_pair(4, curses.COLOR_CYAN, curses.COLOR_BLACK)    # UI
        curses.init_pair(5, curses.COLOR_MAGENTA, curses.COLOR_BLACK) # Title
        curses.init_pair(6, curses.COLOR_WHITE, curses.COLOR_BLACK)   # Text

    def draw_border(self, window, height, width):
        """Draw game border"""
        for i in range(width):
            window.addstr(0, i, "═", curses.color_pair(4))
            window.addstr(height-1, i, "═", curses.color_pair(4))
        for i in range(height):
            window.addstr(i, 0, "║", curses.color_pair(4))
            window.addstr(i, width-1, "║", curses.color_pair(4))
        window.addstr(0, 0, "╔", curses.color_pair(4))
        window.addstr(0, width-1, "╗", curses.color_pair(4))
        window.addstr(height-1, 0, "╚", curses.color_pair(4))
        window.addstr(height-1, width-1, "╝", curses.color_pair(4))

    def draw_ui(self, window, height, width):
        """Draw score and info"""
        # Title
        title = "🐍 PROMPT SNAKE ✨"
        window.addstr(1, (width - len(title)) // 2, title,
                     curses.color_pair(5) | curses.A_BOLD)

        # Score
        score_text = f"Score: {self.score}  |  High: {self.high_score}  |  Level: {self.level}"
        window.addstr(2, (width - len(score_text)) // 2, score_text,
                     curses.color_pair(4))

        # Controls
        controls = "arrows: move  |  p: pause  |  q: quit"
        window.addstr(height-2, (width - len(controls)) // 2, controls,
                     curses.color_pair(6))

    def show_start_screen(self, window, height, width):
        """Show game start screen"""
        window.clear()
        self.draw_border(window, height, width)

        messages = [
            ("🐍 PROMPT SNAKE ✨", 5, curses.color_pair(5) | curses.A_BOLD),
            ("", 6, 0),
            ("Collect AI concepts to grow!", 7, curses.color_pair(4)),
            ("Avoid the bugs! 🐛", 8, curses.color_pair(3)),
            ("", 9, 0),
            ("⬆️  ⬇️  ⬅️  ➡️  to move", 10, curses.color_pair(6)),
            ("", 11, 0),
            ("Press SPACE to start!", 13, curses.color_pair(2) | curses.A_BLINK),
            ("Press Q to quit", 14, curses.color_pair(6)),
        ]

        for text, row, style in messages:
            if text:
                col = (width - len(text)) // 2
                window.addstr(row, col, text, style)

        window.refresh()

        # Wait for space or q
        while True:
            key = window.getch()
            if key == ord(' '):
                return True
            elif key == ord('q'):
                return False

    def show_game_over(self, window, height, width, won=False):
        """Show game over screen"""
        window.clear()
        self.draw_border(window, height, width)

        if won:
            messages = [
                ("🎉 LEVEL COMPLETE! 🎉", 7, curses.color_pair(2) | curses.A_BOLD),
                ("", 8, 0),
                (f"Final Score: {self.score}", 9, curses.color_pair(4)),
            ]
        else:
            messages = [
                ("💥 GAME OVER! 💥", 7, curses.color_pair(3) | curses.A_BOLD),
                ("", 8, 0),
                (f"Final Score: {self.score}", 9, curses.color_pair(4)),
                (f"High Score: {self.high_score}", 10, curses.color_pair(4)),
            ]

        messages.extend([
            ("", 11, 0),
            ("Press SPACE to play again", 12, curses.color_pair(6)),
            ("Press Q to quit", 13, curses.color_pair(6)),
        ])

        for text, row, style in messages:
            if text:
                col = (width - len(text)) // 2
                window.addstr(row, col, text, style)

        window.refresh()

        # Wait for space or q
        while True:
            key = window.getch()
            if key == ord(' '):
                return True
            elif key == ord('q'):
                return False

    def play_game(self, window):
        """Main game loop"""
        height, width = window.getmaxyx()

        # Game area (inside border)
        game_top = 4
        game_bottom = height - 3
        game_left = 2
        game_right = width - 2

        # Initialize snake in the middle
        start_y = (game_top + game_bottom) // 2
        start_x = (game_left + game_right) // 2

        snake = deque([
            [start_y, start_x],
            [start_y, start_x - 1],
            [start_y, start_x - 2]
        ])

        direction = [0, 1]  # Moving right

        # Place first food
        food = self.place_food(snake, game_top, game_bottom, game_left, game_right)
        food_symbol = random.choice(AI_CONCEPTS)

        # Place bugs (obstacles)
        bugs = []
        num_bugs = min(self.level, 5)  # Max 5 bugs
        for _ in range(num_bugs):
            bug = self.place_food(snake + bugs, game_top, game_bottom, game_left, game_right)
            if bug:
                bugs.append(bug)

        window.nodelay(True)  # Non-blocking input
        window.timeout(self.speed)

        paused = False

        while True:
            # Draw everything
            window.clear()
            self.draw_border(window, height, width)
            self.draw_ui(window, height, width)

            # Draw bugs
            for bug in bugs:
                if game_top <= bug[0] < game_bottom and game_left <= bug[1] < game_right:
                    window.addstr(bug[0], bug[1], random.choice(BUGS),
                                curses.color_pair(3))

            # Draw food
            if game_top <= food[0] < game_bottom and game_left <= food[1] < game_right:
                window.addstr(food[0], food[1], food_symbol,
                            curses.color_pair(2) | curses.A_BOLD)

            # Draw snake
            for i, segment in enumerate(snake):
                if game_top <= segment[0] < game_bottom and game_left <= segment[1] < game_right:
                    if i == 0:
                        window.addstr(segment[0], segment[1], "●",
                                    curses.color_pair(1) | curses.A_BOLD)
                    else:
                        window.addstr(segment[0], segment[1], "○",
                                    curses.color_pair(1))

            if paused:
                pause_text = "⏸  PAUSED  ⏸"
                window.addstr(height // 2, (width - len(pause_text)) // 2,
                            pause_text, curses.color_pair(2) | curses.A_BOLD)

            window.refresh()

            # Get input
            try:
                key = window.getch()
            except:
                key = -1

            if key == ord('q'):
                return False
            elif key == ord('p'):
                paused = not paused
                if paused:
                    window.nodelay(False)
                else:
                    window.nodelay(True)
                    window.timeout(self.speed)
                continue
            elif paused:
                continue
            elif key == curses.KEY_UP and direction != [1, 0]:
                direction = [-1, 0]
            elif key == curses.KEY_DOWN and direction != [-1, 0]:
                direction = [1, 0]
            elif key == curses.KEY_LEFT and direction != [0, 1]:
                direction = [0, -1]
            elif key == curses.KEY_RIGHT and direction != [0, -1]:
                direction = [0, 1]

            # Move snake
            head = snake[0].copy()
            head[0] += direction[0]
            head[1] += direction[1]

            # Check collisions with walls
            if (head[0] <= game_top or head[0] >= game_bottom - 1 or
                head[1] <= game_left or head[1] >= game_right - 1):
                self.high_score = max(self.high_score, self.score)
                return self.show_game_over(window, height, width)

            # Check collisions with self
            if head in list(snake):
                self.high_score = max(self.high_score, self.score)
                return self.show_game_over(window, height, width)

            # Check collision with bugs
            if head in bugs:
                self.high_score = max(self.high_score, self.score)
                return self.show_game_over(window, height, width)

            snake.appendleft(head)

            # Check if ate food
            if head == food:
                self.score += 10
                food = self.place_food(snake + bugs, game_top, game_bottom,
                                     game_left, game_right)
                food_symbol = random.choice(AI_CONCEPTS)

                # Level up every 50 points
                if self.score > 0 and self.score % 50 == 0:
                    self.level += 1
                    self.speed = max(50, self.speed - 10)  # Get faster
                    window.timeout(self.speed)

                    # Add another bug
                    if len(bugs) < 10:
                        bug = self.place_food(snake + bugs, game_top, game_bottom,
                                            game_left, game_right)
                        if bug:
                            bugs.append(bug)
            else:
                snake.pop()

            time.sleep(0.01)  # Small delay for smoothness

    def place_food(self, obstacles, top, bottom, left, right):
        """Place food in random location avoiding obstacles"""
        max_attempts = 100
        for _ in range(max_attempts):
            food = [
                random.randint(top + 1, bottom - 2),
                random.randint(left + 1, right - 2)
            ]
            if food not in obstacles:
                return food
        return None

    def run(self, stdscr):
        """Main game controller"""
        curses.curs_set(0)  # Hide cursor
        self.setup_colors()

        height, width = stdscr.getmaxyx()

        # Check minimum size
        if height < 20 or width < 50:
            stdscr.addstr(0, 0, "Terminal too small! Need at least 50x20")
            stdscr.getch()
            return

        while True:
            # Show start screen
            if not self.show_start_screen(stdscr, height, width):
                break

            # Reset game
            self.score = 0
            self.level = 1
            self.speed = 150

            # Play game
            if not self.play_game(stdscr):
                break

def main():
    game = PromptSnake()
    try:
        curses.wrapper(game.run)
    except KeyboardInterrupt:
        pass
    print("\n🐍 Thanks for playing Prompt Snake! ✨\n")

if __name__ == "__main__":
    main()
