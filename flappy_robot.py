import turtle
import random
import time

# Game configuration
GRAVITY = -0.5
FLAP_POWER = 8
PIPE_SPEED = 3
PIPE_GAP = 150
PIPE_WIDTH = 60
GAME_SPEED = 0.02

# Set up the screen
wn = turtle.Screen()
wn.title("Flappy Robot - Plus Ultra Edition")
wn.bgcolor("#87CEEB")  # Sky blue
wn.setup(width=800, height=600)
wn.tracer(0)

# Robot (player)
robot = turtle.Turtle()
robot.shape("square")
robot.color("#4A4A4A")
robot.shapesize(stretch_wid=1.5, stretch_len=1.5)
robot.penup()
robot.goto(-200, 0)
robot.velocity = 0

# Draw robot details (eyes, antennae)
def draw_robot_eyes():
    eyes = turtle.Turtle()
    eyes.hideturtle()
    eyes.penup()
    eyes.color("#00FF00")
    eyes.goto(-200, 0)
    eyes.dot(10)
    return eyes

robot_eyes = draw_robot_eyes()

# Score display
score = 0
high_score = 0
score_display = turtle.Turtle()
score_display.speed(0)
score_display.color("white")
score_display.penup()
score_display.hideturtle()
score_display.goto(0, 250)
score_display.write(f"Score: {score}  High Score: {high_score}",
                   align="center", font=("Arial", 20, "bold"))

# Game state
game_over = False
pipes = []

# Pipe class
class Pipe:
    def __init__(self, x):
        self.x = x
        gap_y = random.randint(-150, 150)

        # Top pipe
        self.top = turtle.Turtle()
        self.top.speed(0)
        self.top.shape("square")
        self.top.color("#228B22")  # Forest green
        self.top.shapesize(stretch_wid=15, stretch_len=3)
        self.top.penup()
        self.top.goto(x, gap_y + PIPE_GAP/2 + 150)

        # Bottom pipe
        self.bottom = turtle.Turtle()
        self.bottom.speed(0)
        self.bottom.shape("square")
        self.bottom.color("#228B22")
        self.bottom.shapesize(stretch_wid=15, stretch_len=3)
        self.bottom.penup()
        self.bottom.goto(x, gap_y - PIPE_GAP/2 - 150)

        self.scored = False

    def move(self):
        self.x -= PIPE_SPEED
        self.top.setx(self.x)
        self.bottom.setx(self.x)

    def is_off_screen(self):
        return self.x < -450

    def collides_with_robot(self, robot):
        robot_x = robot.xcor()
        robot_y = robot.ycor()

        # Check if robot is in the x-range of the pipe
        if self.x - PIPE_WIDTH/2 < robot_x < self.x + PIPE_WIDTH/2:
            # Check if robot hits top or bottom pipe
            top_pipe_bottom = self.top.ycor() - 150
            bottom_pipe_top = self.bottom.ycor() + 150

            if robot_y > top_pipe_bottom or robot_y < bottom_pipe_top:
                return True
        return False

    def remove(self):
        self.top.hideturtle()
        self.bottom.hideturtle()

# Create initial pipes
def create_pipe():
    pipe = Pipe(400)
    pipes.append(pipe)

# Flap function
def flap():
    global game_over
    if not game_over:
        robot.velocity = FLAP_POWER

# Restart game
def restart_game():
    global game_over, score, robot, pipes

    # Reset game state
    game_over = False
    score = 0
    robot.goto(-200, 0)
    robot.velocity = 0

    # Remove all pipes
    for pipe in pipes:
        pipe.remove()
    pipes.clear()

    # Update score display
    score_display.clear()
    score_display.write(f"Score: {score}  High Score: {high_score}",
                       align="center", font=("Arial", 20, "bold"))

# Game over display
game_over_display = turtle.Turtle()
game_over_display.hideturtle()
game_over_display.penup()
game_over_display.color("red")

# Instructions display
instructions = turtle.Turtle()
instructions.hideturtle()
instructions.penup()
instructions.color("white")
instructions.goto(0, -250)
instructions.write("Press SPACE to flap | Press R to restart",
                  align="center", font=("Arial", 16, "normal"))

# Key bindings
wn.listen()
wn.onkeypress(flap, "space")
wn.onkeypress(restart_game, "r")

# Pipe spawn timer
pipe_timer = 0

# Main game loop
while True:
    wn.update()
    time.sleep(GAME_SPEED)

    if not game_over:
        # Apply gravity and update robot position
        robot.velocity += GRAVITY
        new_y = robot.ycor() + robot.velocity
        robot.sety(new_y)

        # Update robot eyes position
        robot_eyes.goto(robot.xcor(), robot.ycor())

        # Check if robot hits top or bottom of screen
        if robot.ycor() > 280 or robot.ycor() < -280:
            game_over = True
            game_over_display.goto(0, 0)
            game_over_display.write("GAME OVER!", align="center",
                                   font=("Arial", 36, "bold"))
            if score > high_score:
                high_score = score
                score_display.clear()
                score_display.write(f"Score: {score}  High Score: {high_score}",
                                  align="center", font=("Arial", 20, "bold"))

        # Spawn pipes
        pipe_timer += 1
        if pipe_timer > 75:  # Spawn a new pipe every 75 frames
            create_pipe()
            pipe_timer = 0

        # Move pipes and check collisions
        for pipe in pipes[:]:
            pipe.move()

            # Check collision
            if pipe.collides_with_robot(robot):
                game_over = True
                game_over_display.goto(0, 0)
                game_over_display.write("GAME OVER!", align="center",
                                       font=("Arial", 36, "bold"))
                if score > high_score:
                    high_score = score
                    score_display.clear()
                    score_display.write(f"Score: {score}  High Score: {high_score}",
                                      align="center", font=("Arial", 20, "bold"))

            # Check if robot passed the pipe
            if not pipe.scored and pipe.x < robot.xcor():
                pipe.scored = True
                score += 1
                score_display.clear()
                score_display.write(f"Score: {score}  High Score: {high_score}",
                                  align="center", font=("Arial", 20, "bold"))

            # Remove off-screen pipes
            if pipe.is_off_screen():
                pipe.remove()
                pipes.remove(pipe)
    else:
        # Clear game over message when restarting
        if game_over:
            game_over_display.clear()

wn.mainloop()
