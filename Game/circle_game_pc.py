import pygame
import math
import random
import openai
from openai import OpenAI
import time
import pygame.midi
import mido
import os
import random
from gtts import gTTS
import os
import pygame




"""
important parameters
"""
top_text = "Ton pote dois t'acheter un kebab ?"
mid = mido.MidiFile('song/pirate_caraibe.mid')

"""
iniiate bounce music
"""
pygame.midi.init()
midi_out = pygame.midi.Output(pygame.midi.get_default_output_id())
last_midi_time = 0



"""
extract from midi file
"""


melody = []
for msg in mid:
    if msg.type == 'note_on' and msg.velocity > 0:
        melody.append(msg.note)
note_index = 200

"""
play the notes
"""
def play_next_midi_note():
    global note_index, last_midi_time
    now = pygame.time.get_ticks()
    if now - last_midi_time < 100:
        return  # skip if less than 0.1 seconds since last note
    note = melody[note_index]
    velocity = 100  # volume
    midi_out.note_on(note, velocity)  # Start the note
    pygame.time.set_timer(pygame.USEREVENT + 1, 100)  # Turn off after 150 ms
    last_midi_time = now
    note_index = (note_index + 1) % len(melody)
    
    
    
"""
Generate Question with Chatgpt
"""



"""
# Example usage
top_text = ask_chatgpt(
    "Generates a short sentence (less than 40 characters)"
    "with a simple, familiar, yes/no question"
    "that can be sent to a friend for fun or teasing."
    "Examples: 'Will you take me out to dinner?', 'Are we going to Japan?', "
    "Will you pass your exam?', 'Do you owe me a kebab?', 'Are you stupid?', 'Do you have a small dick?'."
    "No overly complicated or absurd sentences, and just send me the generated sentence, nothing more."
    )
print("OpenRouter says:", top_text)
"""



"""
Initialize Pygame and its mixer, hide mouse cursor for immersive gameplay.
"""
pygame.init()
pygame.mixer.init()
pygame.mouse.set_visible(False)




"""
Load sound effects and set volume levels for game feedback.
"""

pop_sound = pygame.mixer.Sound("pop.mp3")
ice_sound = pygame.mixer.Sound("ice.mp3")
bounce_sound = pygame.mixer.Sound("bounce.wav")
pop_sound.set_volume(0.4)
ice_sound.set_volume(0.1)
bounce_sound.set_volume(0.2)



"""
Game configuration variables and constants like colors, sizes, and texts.
"""

radius_shift = 0  # combien on a "resserré" le tout
RADIUS_STEP = 15  # combien on rapproche à chaque destruction

WIDTH, HEIGHT = 1920, 1080
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Two Balls Bouncing")
clock = pygame.time.Clock()

ball_name_1 = "Oui"
ball_name_2 = "Non"
BALL_INITIAL_SPEED_MULTIPLIER = 1.5
ball_radius = 15
NUM_CIRCLES = 13
GAP_WIDTH = math.radians(60)
START_RADIUS = 75
END_RADIUS = 300

# Colors
BALL_COLOR_1 = (0, 0, 128)
BALL_COLOR_2 = (220, 20, 60)
BG_COLOR = (30, 30, 30)
CIRCLE_COLOR = (255, 255, 255)
TEXT_COLOR = (255, 255, 255)
CENTER = (WIDTH // 2, HEIGHT // 2 + 50)

# Starfield settings
NUM_STARS = 100
STAR_MIN_RADIUS = 1
STAR_MAX_RADIUS = 2
STAR_SPEED_RANGE = (0.1, 0.4)
STAR_COLOR = (255, 255, 255, 80)


# PowerUp settings
POWERUP_COLOR = (100, 180, 200)
POWERUP_RADIUS = 15
POWERUP_SPAWN_TIME = 5000  # milliseconds
POWERUP_DURATION = 1000    # milliseconds freeze effect
current_powerup_spawn_radius = START_RADIUS
RADIUS_STEP = (END_RADIUS - START_RADIUS) / NUM_CIRCLES
circles_destroyed = 0  # update this in your game logic when a circle is destroyed


star_surf = pygame.Surface((4, 4), pygame.SRCALPHA)  
pygame.draw.circle(star_surf, STAR_COLOR, (2, 2), 2)
stars = []
for _ in range(NUM_STARS):
    x = random.uniform(0, WIDTH)
    y = random.uniform(0, HEIGHT)
    speed = random.uniform(*STAR_SPEED_RANGE)
    stars.append({"pos": [x, y], "speed": speed})

# Background gradient colors
BG_TOP_COLOR = (10, 20, 60)       
BG_BOTTOM_COLOR = (5, 5, 15)      

# State
font = pygame.font.SysFont(None, 100)
top_text_font = pygame.font.SysFont(None, 48)
pop_effects = []
winner = None
score1 = 0
score2 = 0
freeze_timer_1 = 0
freeze_timer_2 = 0
last_powerup_spawn = pygame.time.get_ticks()
powerup_active = False

"""
Creation of the line effect
"""
bounce_lines = {"ball1": None, "ball2": None}

def create_random_line_through_point(point, color):
    angle = random.uniform(0, math.pi)
    dx = math.cos(angle)
    dy = math.sin(angle)

    x0 = point[0] - dx * 2000
    y0 = point[1] - dy * 2000
    x1 = point[0] + dx * 2000
    y1 = point[1] + dy * 2000

    return ((x0, y0), (x1, y1), pygame.time.get_ticks(), color)




"""
Creation of flash effect
"""
flash_active = False
flash_color = (0, 0, 0)
flash_start_time = 0
flash_duration = 200  # milliseconds
def trigger_flash(color):
    global flash_active, flash_color, flash_start_time
    flash_active = True
    flash_color = color
    flash_start_time = pygame.time.get_ticks()
"""
Generate a smooth vertical background gradient surface.
"""

def create_gradient_surface(width, height, top_color, bottom_color):
    gradient_surf = pygame.Surface((width, height))
    for y in range(height):
        ratio = y / height
        r = int(top_color[0] * (1 - ratio) + bottom_color[0] * ratio)
        g = int(top_color[1] * (1 - ratio) + bottom_color[1] * ratio)
        b = int(top_color[2] * (1 - ratio) + bottom_color[2] * ratio)
        pygame.draw.line(gradient_surf, (r, g, b), (0, y), (width, y))
    return gradient_surf

background_surface = create_gradient_surface(WIDTH, HEIGHT, BG_TOP_COLOR, BG_BOTTOM_COLOR)


"""
Draw the dynamic background including animated starfield.
"""
def draw_background(surface):
    surface.blit(background_surface, (0, 0))

    for star in stars:
        # Move star downward
        star["pos"][1] += star["speed"]

        # Respawn at top if off screen
        if star["pos"][1] > HEIGHT:
            star["pos"][0] = random.uniform(0, WIDTH)
            star["pos"][1] = 0

        surface.blit(star_surf, star["pos"])



"""
Class representing a ball object with position, velocity, and trail effect.
"""
class Ball:
    def __init__(self, pos, vel, radius, color, label):
        self.pos = pos
        self.vel = vel
        self.radius = radius
        self.color = color
        self.label = label
        self.trail = []

    def update(self):
        self.trail.append(tuple(self.pos))
        if len(self.trail) > 20:
            self.trail.pop(0)
        self.pos[0] += self.vel[0]
        self.pos[1] += self.vel[1]

    def draw(self, surface):
        speed = math.hypot(self.vel[0], self.vel[1])
        if speed == 0:
            direction = (0, 0)
        else:
            direction = (self.vel[0] / speed, self.vel[1] / speed)

        trail_len = len(self.trail)
        for i, p in enumerate(self.trail):
            progress = i / trail_len  # 0 = oldest, 1 = newest

            # Start the trail half inside the ball, so add offset of half radius
            base_shift = self.radius * -0.5

            # Total shift is base_shift plus gradual shift along trail
            shift_amount = base_shift + progress * 15

            shifted_x = p[0] - direction[0] * shift_amount
            shifted_y = p[1] - direction[1] * shift_amount

            min_radius = 2
            max_radius = self.radius * 0.6
            r = int(min_radius + (max_radius - min_radius) * progress)

            alpha = int(255 * progress)

            trail_surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(trail_surf, (*self.color, alpha), (r, r), r)
            surface.blit(trail_surf, (shifted_x - r, shifted_y - r))        
        
        pygame.draw.circle(surface, self.color, (int(self.pos[0]), int(self.pos[1])), self.radius)
        font_size = max(10, int(self.radius * 1.25))
        font = pygame.font.SysFont(None, font_size)
        label_surf = font.render(self.label, True, (255, 255, 255))
        label_rect = label_surf.get_rect(center=(int(self.pos[0]), int(self.pos[1])))
        surface.blit(label_surf, label_rect)





"""
Visual pop effect triggered on circle destruction or ball bounce.
"""
class PopEffect:
    def __init__(self, center, radius, color, num_particles=60):
        self.particles = []
        for _ in range(num_particles):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 6)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            self.particles.append({
                "pos": [center[0] + radius * math.cos(angle), center[1] + radius * math.sin(angle)],
                "vel": [vx, vy],
                "lifetime": 60,
                "color": color
            })

    def update(self):
        for p in self.particles:
            p["pos"][0] += p["vel"][0]
            p["pos"][1] += p["vel"][1]
            p["lifetime"] -= 1
        self.particles = [p for p in self.particles if p["lifetime"] > 0]

    def draw(self, surface):
        for p in self.particles:
            alpha = max(0, min(255, int(255 * (p["lifetime"] / 60))))
            r = 3
            surf = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*p["color"], alpha), (r, r), r)
            surface.blit(surf, (p["pos"][0] - r, p["pos"][1] - r))

    def is_done(self):
        return len(self.particles) == 0




"""
Generate circles with gaps positioned randomly, rotating in alternating directions.
"""
def generate_circles(num, start_r, end_r, gap_width):
    radii = [start_r + i * (end_r - start_r) / (num - 1) for i in range(num)]
    circles = []
    for i in range(num):
        gap_start = random.uniform(0, 2 * math.pi)
        rotation_speed = random.uniform(0.01, 0.03) * (-1 if i % 2 == 0 else 1)
        initial_r = radii[i]
        circles.append({
            "radius": initial_r,
            "target_radius": initial_r, 
            "gap_start": gap_start,
            "gap_width": gap_width,
            "color": CIRCLE_COLOR,
            "destroyed": False,
            "rotation_speed": rotation_speed
        })
    return circles






"""
Draw a circle with a transparent gap to simulate missing segments.
"""
def draw_circle_with_gap(surface, center, radius, gap_start, gap_width, color, width=3):
    steps = int(circle["radius"] * 2)
    angle_step = 2 * math.pi / steps
    for i in range(steps):
        angle = i * angle_step
        gap_end = (gap_start + gap_width) % (2 * math.pi)
        if gap_start < gap_end:
            if gap_start <= angle <= gap_end:
                continue
        else:
            if angle >= gap_start or angle <= gap_end:
                continue
        x1 = center[0] + radius * math.cos(angle)
        y1 = center[1] + radius * math.sin(angle)
        x2 = center[0] + radius * math.cos(angle + angle_step)
        y2 = center[1] + radius * math.sin(angle + angle_step)
        pygame.draw.line(surface, color, (x1, y1), (x2, y2), width)




"""
Check if a given angle falls within the current gap of a circle.
"""
def is_in_gap(angle, gap_start, gap_width):
    angle %= 2 * math.pi
    gap_end = (gap_start + gap_width) % (2 * math.pi)
    return gap_start <= angle <= gap_end if gap_start < gap_end else angle >= gap_start or angle <= gap_end




"""
Randomize the bounce direction slightly to avoid perfectly predictable reflection.
"""
def randomize_bounce(normal):
    angle_offset = random.uniform(-0.3, 0.3)
    angle = math.atan2(normal[1], normal[0]) + angle_offset
    return [math.cos(angle), math.sin(angle)]






"""
Draw the power-up circle with a detailed snowflake/star icon inside it.
"""
def draw_powerup(surface, pos):
    def draw_branch(surf, x, y, angle, length, depth):
        if depth == 0 or length < 2:
            return
        end_x = x + length * math.cos(math.radians(angle))
        end_y = y + length * math.sin(math.radians(angle))
        pygame.draw.line(surf, (255, 255, 255), (x, y), (end_x, end_y), 2)

        branch_length = length * 0.6
        offset_x = x + (length * 0.5) * math.cos(math.radians(angle))
        offset_y = y + (length * 0.5) * math.sin(math.radians(angle))
        draw_branch(surf, offset_x, offset_y, angle - 30, branch_length, depth - 1)
        draw_branch(surf, offset_x, offset_y, angle + 30, branch_length, depth - 1)

    # Draw powerup background circle
    pygame.draw.circle(surface, POWERUP_COLOR, pos, POWERUP_RADIUS)

    # Draw snowflake branches
    for i in range(6):
        angle = i * 60
        draw_branch(surface, pos[0], pos[1], angle, POWERUP_RADIUS * 0.8, 2)

    # Central dot (styled core)
    pygame.draw.circle(surface, (255, 255, 255), pos, 3)






def get_powerup_spawn_radius():
    remaining = [c["radius"] for c in circles if not c["destroyed"]]
    if not remaining:
        return START_RADIUS  # fallback
    return min(remaining) - 20  # margin to keep it visually inside


def get_random_powerup_position():
    angle = random.uniform(0, 2 * math.pi)
    max_radius = get_powerup_spawn_radius() - POWERUP_RADIUS  # leave margin so powerup not outside
    radius = random.uniform(0, max_radius)
    x = CENTER[0] + radius * math.cos(angle)
    y = CENTER[1] + radius * math.sin(angle)
    return [int(x), int(y)]

        
        
        
"""
Check collision between a ball and the power-up.
"""
def check_powerup_collision(ball, other_ball_id):
    global powerup_pos, powerup_active, freeze_timer_1, freeze_timer_2, last_powerup_spawn
    dx = ball.pos[0] - powerup_pos[0]
    dy = ball.pos[1] - powerup_pos[1]
    if math.hypot(dx, dy) <= ball.radius + POWERUP_RADIUS:
        ice_sound.play()
        last_powerup_spawn = pygame.time.get_ticks()
        powerup_active = False
        
        if other_ball_id == 1:
            freeze_timer_1 = pygame.time.get_ticks() + POWERUP_DURATION
        else:
            freeze_timer_2 = pygame.time.get_ticks() + POWERUP_DURATION


"""
Handle collision detection and response between a ball and all circles.
"""
def handle_collision(ball):
    global score1, score2, circles_destroyed, radius_shift
    dx, dy = ball.pos[0] - CENTER[0], ball.pos[1] - CENTER[1]
    dist = math.hypot(dx, dy)
    angle = math.atan2(dy, dx)

    for circle in circles:
        if circle["destroyed"]:
            continue
        if dist + ball.radius >= circle["radius"]:
            if is_in_gap(angle, circle["gap_start"], circle["gap_width"]):
                circle["destroyed"] = True
                circles_destroyed+=1
                for i, c in enumerate(circles):
                    if not c["destroyed"]:
                        new_target = START_RADIUS + i * (END_RADIUS - START_RADIUS) / (NUM_CIRCLES - 1) - radius_shift - RADIUS_STEP
                        c["target_radius"] = max(50, new_target)
                radius_shift += RADIUS_STEP
                if ball is ball1:
                    score1 += 1
                else:
                    score2 += 1
                pop_effects.append(PopEffect(CENTER, circle["radius"], circle["color"]))
                pop_sound.play()
                trigger_flash(ball.color) 
            else:
                normal = [dx / dist, dy / dist]
                overlap = (dist + ball.radius) - circle["radius"]
                ball.pos[0] -= normal[0] * overlap
                ball.pos[1] -= normal[1] * overlap

                play_next_midi_note()

                randomized = randomize_bounce(normal)
                dot = ball.vel[0] * randomized[0] + ball.vel[1] * randomized[1]
                ball.vel[0] -= 2 * dot * randomized[0]
                ball.vel[1] -= 2 * dot * randomized[1]

                speed_increase = 1.001
                ball.vel[0] *= speed_increase
                ball.vel[1] *= speed_increase
                impact_x = ball.pos[0] + normal[0] * ball.radius
                impact_y = ball.pos[1] + normal[1] * ball.radius
                line_color = BALL_COLOR_2 if ball is ball2 else BALL_COLOR_1
                key = "ball1" if ball is ball1 else "ball2"
                bounce_lines[key] = create_random_line_through_point([impact_x, impact_y], line_color)
                pop_effects.append(PopEffect([impact_x, impact_y], 5, ball.color, num_particles=20))

            break


"""
Lines Collisions
"""

def reflect_ball_off_line(ball, line_start, line_end):
    # Vector from start to end of line
    lx = line_end[0] - line_start[0]
    ly = line_end[1] - line_start[1]

    # Normalize the line direction
    length = math.hypot(lx, ly)
    if length == 0:
        return  # invalid line
    lx /= length
    ly /= length

    # Get the normal vector (perpendicular)
    nx = -ly
    ny = lx

    # Vector from line start to ball
    vx = ball.pos[0] - line_start[0]
    vy = ball.pos[1] - line_start[1]

    # Project that vector onto the normal
    dist = vx * nx + vy * ny

    # If the distance is within ball radius, reflect
    if abs(dist) < ball.radius:
        # Move ball out of line
        ball.pos[0] -= nx * (ball.radius - dist)
        ball.pos[1] -= ny * (ball.radius - dist)

        # Reflect velocity over normal
        dot = ball.vel[0] * nx + ball.vel[1] * ny
        ball.vel[0] -= 2 * dot * nx
        ball.vel[1] -= 2 * dot * ny

        # Add speed boost (optional)
        speed_up = 1.0
        ball.vel[0] *= speed_up
        ball.vel[1] *= speed_up

        pop_effects.append(PopEffect(ball.pos[:], 5, ball.color, num_particles=10))

"""
Initialize game objects: circles and balls with initial positions and velocities.
"""
circles = generate_circles(NUM_CIRCLES, START_RADIUS, END_RADIUS, GAP_WIDTH)
ball1 = Ball([CENTER[0] - 50, CENTER[1]], [3.5*BALL_INITIAL_SPEED_MULTIPLIER, 2.5*BALL_INITIAL_SPEED_MULTIPLIER], ball_radius, BALL_COLOR_1, ball_name_1)
ball2 = Ball([CENTER[0] + 50, CENTER[1]], [-2.5*BALL_INITIAL_SPEED_MULTIPLIER, 3.5*BALL_INITIAL_SPEED_MULTIPLIER], ball_radius, BALL_COLOR_2, ball_name_2)

def read_text(top_text) :
    tts = gTTS(text=top_text, lang='fr')  # French voice
    tts.save("top_text.mp3")

    # Play using pygame mixer
    pygame.mixer.init()
    pygame.mixer.music.load("top_text.mp3")
    pygame.mixer.music.play()



"""
Main game loop: handle events, update game state, check collisions, draw everything.
"""
running = True
first_powerup = True
first  = True
while running:
    draw_background(screen)
    now = pygame.time.get_ticks()
    if powerup_active :
        draw_powerup(screen, powerup_pos)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.USEREVENT + 1:
            midi_out.note_off(melody[note_index - 1], 100)  # Stop the previous note


    for circle in circles:
        if not circle["destroyed"]:
            # ✅ Animate shrinking
            circle["radius"] += 0.1 * (circle["target_radius"] - circle["radius"])

            # ✅ Keep rotating
            circle["gap_start"] = (circle["gap_start"] + circle["rotation_speed"]) % (2 * math.pi)

    for circle in circles:
        if not circle["destroyed"]:
            draw_circle_with_gap(screen, CENTER, circle["radius"], circle["gap_start"], circle["gap_width"], circle["color"], 3)

    if not winner:
        if freeze_timer_1 < now:
            ball1.update()
        if freeze_timer_2 < now:
            ball2.update()
        handle_collision(ball1)
        handle_collision(ball2)
        
        for line in bounce_lines.values():
            if line is not None:
                (x0, y0), (x1, y1), _, _ = line
                reflect_ball_off_line(ball1, (x0, y0), (x1, y1))
                reflect_ball_off_line(ball2, (x0, y0), (x1, y1))
                

        # Check collision with the power-up
        if powerup_active and now >4000:
            check_powerup_collision(ball1, 2)
            check_powerup_collision(ball2, 1)

        # Respawn the power-up after some time
        if now - last_powerup_spawn > POWERUP_SPAWN_TIME and powerup_active==False :
            powerup_pos = get_random_powerup_position()
            powerup_active = True

    if all(c["destroyed"] for c in circles) and winner is None:
        pop_effects.clear()
        winner = f"{ball_name_1}" if score1 > score2 else f"{ball_name_2}" if score2 > score1 else "It's a tie!"
        winner_color = BALL_COLOR_1 if score1 > score2 else BALL_COLOR_2 if score2 > score1 else (255, 255, 255)
        
    for effect in pop_effects:
        effect.update()
        effect.draw(screen)
    pop_effects[:] = [e for e in pop_effects if not e.is_done()]

    for circle in circles:
        if not circle["destroyed"]:
            draw_circle_with_gap(screen, CENTER, circle["radius"], circle["gap_start"], circle["gap_width"], circle["color"], 3)

    if not winner:
        ball1.draw(screen)
        ball2.draw(screen)

    top_text_surf = top_text_font.render(top_text, True, TEXT_COLOR)
    screen.blit(top_text_surf, top_text_surf.get_rect(center=(WIDTH // 2, 175)))

    for i, (score, color, name) in enumerate([
        (score1, BALL_COLOR_1, ball_name_1),
        (score2, BALL_COLOR_2, ball_name_2)
    ]):
        box = pygame.Rect(WIDTH // 2 - 300 + i * 500, 275, 100, 50)
        
        # Draw score box
        pygame.draw.rect(screen, color, box, border_radius=8)

        # Draw score number inside the box
        score_text = top_text_font.render(str(score), True, (255, 255, 255))
        screen.blit(score_text, score_text.get_rect(center=box.center))

        # Draw the label above the box
        label_text = top_text_font.render(name, True, color)
        label_rect = label_text.get_rect(center=(box.centerx, box.top -20))
        screen.blit(label_text, label_rect)




    """
    Display winner message and keep animating background stars for a while before quitting.
    """
    if winner:
        # Show winner text
        text = font.render(f"{winner}", True, winner_color)
        screen.blit(text, text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50)))


        pygame.display.flip()

        # Wait for 5 seconds but keep animating stars by continuing the loop
        wait_start = pygame.time.get_ticks()
        while pygame.time.get_ticks() - wait_start < 3000:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()

            # Update and draw background with stars animating
            draw_background(screen)

            top_text_surf = top_text_font.render(top_text, True, TEXT_COLOR)
            screen.blit(top_text_surf, top_text_surf.get_rect(center=(WIDTH // 2, 175)))

            for i, (score, color, name) in enumerate([
                (score1, BALL_COLOR_1, ball_name_1),
                (score2, BALL_COLOR_2, ball_name_2)
            ]):
                box = pygame.Rect(WIDTH // 2 - 300 + i * 500, 275, 100, 50)
                
                # Draw score box
                pygame.draw.rect(screen, color, box, border_radius=8)

                # Draw score number inside the box
                score_text = top_text_font.render(str(score), True, (255, 255, 255))
                screen.blit(score_text, score_text.get_rect(center=box.center))

                # Draw the label above the box
                label_text = top_text_font.render(name, True, color)
                label_rect = label_text.get_rect(center=(box.centerx, box.top - 20))
                screen.blit(label_text, label_rect)
            # Draw winner text again on top of background
            screen.blit(text, text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
            pygame.display.flip()
            clock.tick(60)

        running = False
        
    line_lifetime = 250  # milliseconds
    now = pygame.time.get_ticks()

    for key in list(bounce_lines.keys()):
        line = bounce_lines[key]
        if line is not None:
            (x0, y0), (x1, y1), spawn_time, color = line
            if now - spawn_time < line_lifetime:
                pygame.draw.line(screen, color, (x0, y0), (x1, y1), 10)
            else:
                bounce_lines[key] = None  
    now = pygame.time.get_ticks()
    if flash_active:
        if now - flash_start_time < flash_duration:
            flash_surface = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            flash_surface.fill(flash_color + (100,))  # 100 is alpha for semi-transparent
            screen.blit(flash_surface, (0, 0))
        else:
            flash_active = False
    pygame.display.flip()
    clock.tick(60)
    if first :
        first = False
        time.sleep(2)
        read_text(top_text)
        

pygame.quit()
midi_out.close()
pygame.midi.quit()



