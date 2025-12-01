"""
Simple Snake Game using turtle and OOP.

How it works (brief):
- Snake is a list of turtle segments. Head is segments[0].
- Food is a turtle placed randomly within the play area.
- Scoreboard displays current score and high score (saved to data.txt).
- Game loop updates movement, checks collisions (food, walls, self).
"""

import turtle
import time
import random
import os

# ---------- CONSTANTS ----------
WIDTH, HEIGHT = 600, 600       # screen size
DELAY = 0.09                   # base movement delay (lower is faster)
SEG_SIZE = 20                  # size of each snake segment
BOUNDARY = (WIDTH // 2) - 20   # collision boundary for walls (padding)
DATA_FILE = "data.txt"         # file to store high score

# ---------- SNAKE CLASS ----------
class Snake:
    def __init__(self):
        self.segments = []
        self.create_snake()
        self.head = self.segments[0]
        self.direction = "stop"

    def create_snake(self):
        """Start with 3 segments in the middle."""
        start_positions = [(0, 0), (-SEG_SIZE, 0), (-SEG_SIZE*2, 0)]
        for pos in start_positions:
            self.add_segment(pos)

    def add_segment(self, position):
        t = turtle.Turtle("square")
        t.penup()
        t.color("green")
        t.goto(position)
        self.segments.append(t)

    def extend(self):
        """Add a new segment to the snake at the last segment's position."""
        last_pos = self.segments[-1].position()
        self.add_segment(last_pos)

    def move(self):
        """Move snake: move tail segments to follow the one before."""
        # Move segments from tail to head
        for idx in range(len(self.segments)-1, 0, -1):
            new_x = self.segments[idx-1].xcor()
            new_y = self.segments[idx-1].ycor()
            self.segments[idx].goto(new_x, new_y)
        # Move head
        if self.direction == "up":
            self.head.sety(self.head.ycor() + SEG_SIZE)
        if self.direction == "down":
            self.head.sety(self.head.ycor() - SEG_SIZE)
        if self.direction == "left":
            self.head.setx(self.head.xcor() - SEG_SIZE)
        if self.direction == "right":
            self.head.setx(self.head.xcor() + SEG_SIZE)

    # Direction setters - prevent 180 degree turns
    def go_up(self):
        if self.direction != "down":
            self.direction = "up"

    def go_down(self):
        if self.direction != "up":
            self.direction = "down"

    def go_left(self):
        if self.direction != "right":
            self.direction = "left"

    def go_right(self):
        if self.direction != "left":
            self.direction = "right"

    def reset(self):
        """Clear current snake and recreate. Used when game over."""
        for seg in self.segments:
            seg.goto(1000, 1000)  # move off-screen
        self.segments.clear()
        self.create_snake()
        self.head = self.segments[0]
        self.direction = "stop"

# ---------- FOOD CLASS ----------
class Food(turtle.Turtle):
    def __init__(self):
        super().__init__(shape="circle")
        self.penup()
        self.shapesize(stretch_len=0.9, stretch_wid=0.9)  # slightly smaller
        self.color("red")
        self.speed("fastest")
        self.refresh()

    def refresh(self):
        """Place food at a random grid-aligned location inside the boundary."""
        max_x = (WIDTH // 2) - SEG_SIZE
        max_y = (HEIGHT // 2) - SEG_SIZE
        x = random.randrange(-max_x + 10, max_x - 10, SEG_SIZE)
        y = random.randrange(-max_y + 10, max_y - 10, SEG_SIZE)
        self.goto(x, y)

# ---------- SCOREBOARD CLASS ----------
class Scoreboard(turtle.Turtle):
    def __init__(self):
        super().__init__()
        self.score = 0
        self.high_score = self.load_high_score()
        self.hideturtle()
        self.penup()
        self.goto(0, HEIGHT//2 - 40)
        self.update_scoreboard()

    def load_high_score(self):
        if not os.path.exists(DATA_FILE):
            with open(DATA_FILE, "w") as f:
                f.write("0")
            return 0
        with open(DATA_FILE, "r") as f:
            try:
                return int(f.read().strip())
            except:
                return 0

    def save_high_score(self):
        with open(DATA_FILE, "w") as f:
            f.write(str(self.high_score))

    def increase_score(self):
        self.score += 1
        if self.score > self.high_score:
            self.high_score = self.score
        self.update_scoreboard()

    def reset(self):
        self.score = 0
        self.update_scoreboard()

    def update_scoreboard(self):
        self.clear()
        self.write(f"Score: {self.score}  High Score: {self.high_score}", align="center", font=("Courier", 18, "normal"))

# ---------- GAME SETUP ----------
def setup_screen():
    screen = turtle.Screen()
    screen.setup(width=WIDTH, height=HEIGHT)
    screen.title("Snake Game (Turtle + OOP) - by You")
    screen.bgcolor("black")
    screen.tracer(0)  # turn off automatic screen updates
    return screen

# ---------- MAIN GAME ----------
def main():
    screen = setup_screen()
    snake = Snake()
    food = Food()
    scoreboard = Scoreboard()

    # Keyboard bindings
    screen.listen()
    screen.onkey(snake.go_up, "Up")
    screen.onkey(snake.go_down, "Down")
    screen.onkey(snake.go_left, "Left")
    screen.onkey(snake.go_right, "Right")

    # Game loop
    running = True
    speed = DELAY
    while running:
        screen.update()
        time.sleep(speed)
        snake.move()

        # --- Check collision with food ---
        if snake.head.distance(food) < 15:
            food.refresh()
            snake.extend()
            scoreboard.increase_score()
            # optional: speed up slightly every 5 points
            if scoreboard.score % 5 == 0:
                speed = max(0.03, speed - 0.01)

        # --- Check collision with wall ---
        x, y = snake.head.xcor(), snake.head.ycor()
        if abs(x) > BOUNDARY or abs(y) > BOUNDARY:
            # Game over: reset snake and scoreboard, save high score
            scoreboard.save_high_score()
            scoreboard.reset()
            snake.reset()
            speed = DELAY  # reset speed

        # --- Check collision with self ---
        for segment in snake.segments[1:]:
            if snake.head.distance(segment) < 10:
                scoreboard.save_high_score()
                scoreboard.reset()
                snake.reset()
                speed = DELAY
                break

    # On exit, save high score
    scoreboard.save_high_score()
    screen.bye()

if __name__ == "__main__":
    main()