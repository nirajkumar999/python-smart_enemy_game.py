import pygame
import random
import math

pygame.init()

# ---------------- SETTINGS ----------------

WIDTH, HEIGHT = 1000, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Smart Enemy AI Game")

clock = pygame.time.Clock()

WHITE = (255,255,255)
BLACK = (0,0,0)
BLUE = (0,100,255)
RED = (255,0,0)
GREEN = (0,255,0)
YELLOW = (255,255,0)

font = pygame.font.SysFont(None, 30)

# ---------------- PLAYER ----------------

player_size = 40
player = pygame.Rect(100,100,player_size,player_size)

player_speed = 5
player_health = 100

# ---------------- BULLETS ----------------

bullets = []

# ---------------- ENEMY ----------------

class Enemy:

    def __init__(self,x,y):

        self.rect = pygame.Rect(x,y,40,40)

        self.health = 100

        self.speed = 2

        self.state = "PATROL"

        self.patrol_points = [
            (x,y),
            (x+100,y),
            (x+100,y+100),
            (x,y+100)
        ]

        self.current = 0

        self.attack_timer = 0

    def distance_to_player(self):

        return math.sqrt(
            (self.rect.centerx-player.centerx)**2 +
            (self.rect.centery-player.centery)**2
        )

    def move_towards(self,target,speed):

        dx = target[0]-self.rect.centerx
        dy = target[1]-self.rect.centery

        dist = math.sqrt(dx*dx+dy*dy)

        if dist != 0:
            self.rect.x += dx/dist*speed
            self.rect.y += dy/dist*speed

    def update(self):

        global player_health

        dist = self.distance_to_player()

        if self.health < 25:
            self.state = "RETREAT"

        elif dist < 60:
            self.state = "ATTACK"

        elif dist < 250:
            self.state = "CHASE"

        else:
            self.state = "PATROL"

        # -------- PATROL --------

        if self.state == "PATROL":

            target = self.patrol_points[self.current]

            self.move_towards(target,self.speed)

            if abs(self.rect.centerx-target[0]) < 10 and \
               abs(self.rect.centery-target[1]) < 10:

                self.current = (self.current+1)%len(self.patrol_points)

        # -------- CHASE --------

        elif self.state == "CHASE":

            self.move_towards(
                (player.centerx,player.centery),
                self.speed+1
            )

        # -------- ATTACK --------

        elif self.state == "ATTACK":

            self.attack_timer += 1

            if self.attack_timer > 30:

                player_health -= 2
                self.attack_timer = 0

        # -------- RETREAT --------

        elif self.state == "RETREAT":

            dx = self.rect.centerx-player.centerx
            dy = self.rect.centery-player.centery

            dist2 = math.sqrt(dx*dx+dy*dy)

            if dist2 != 0:

                self.rect.x += dx/dist2*3
                self.rect.y += dy/dist2*3

    def draw(self):

        pygame.draw.rect(screen,RED,self.rect)

        pygame.draw.rect(
            screen,
            BLACK,
            (self.rect.x,self.rect.y-10,40,5)
        )

        pygame.draw.rect(
            screen,
            GREEN,
            (
                self.rect.x,
                self.rect.y-10,
                max(0,self.health*0.4),
                5
            )
        )

        txt = font.render(
            self.state,
            True,
            BLACK
        )

        screen.blit(txt,(self.rect.x-10,self.rect.y-30))


# ---------------- CREATE ENEMIES ----------------

enemies = []

for i in range(4):

    enemies.append(
        Enemy(
            random.randint(500,900),
            random.randint(100,600)
        )
    )

# ---------------- SCORE ----------------

score = 0

# ---------------- LOOP ----------------

running = True

while running:

    clock.tick(60)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:

            mx,my = pygame.mouse.get_pos()

            dx = mx-player.centerx
            dy = my-player.centery

            dist = math.sqrt(dx*dx+dy*dy)

            if dist != 0:

                bullets.append([
                    player.centerx,
                    player.centery,
                    dx/dist,
                    dy/dist
                ])

    # -------- PLAYER MOVE --------

    keys = pygame.key.get_pressed()

    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        player.x -= player_speed

    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        player.x += player_speed

    if keys[pygame.K_w] or keys[pygame.K_UP]:
        player.y -= player_speed

    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        player.y += player_speed

    # -------- BULLETS --------

    for bullet in bullets[:]:

        bullet[0] += bullet[2]*10
        bullet[1] += bullet[3]*10

        bullet_rect = pygame.Rect(
            bullet[0],
            bullet[1],
            8,
            8
        )

        for enemy in enemies[:]:

            if bullet_rect.colliderect(enemy.rect):

                enemy.health -= 25

                if bullet in bullets:
                    bullets.remove(bullet)

                if enemy.health <= 0:

                    enemies.remove(enemy)

                    score += 10

                    enemies.append(
                        Enemy(
                            random.randint(500,900),
                            random.randint(100,600)
                        )
                    )

                break

        if bullet in bullets:

            if bullet[0] < 0 or bullet[0] > WIDTH \
               or bullet[1] < 0 or bullet[1] > HEIGHT:

                bullets.remove(bullet)

    # -------- UPDATE ENEMIES --------

    for enemy in enemies:
        enemy.update()

    # -------- DRAW --------

    screen.fill(WHITE)

    pygame.draw.rect(screen,BLUE,player)

    for bullet in bullets:

        pygame.draw.circle(
            screen,
            BLACK,
            (int(bullet[0]),int(bullet[1])),
            4
        )

    for enemy in enemies:
        enemy.draw()

    # PLAYER HEALTH

    pygame.draw.rect(
        screen,
        BLACK,
        (20,20,200,20)
    )

    pygame.draw.rect(
        screen,
        GREEN,
        (20,20,max(0,player_health*2),20)
    )

    score_text = font.render(
        f"Score: {score}",
        True,
        BLACK
    )

    screen.blit(score_text,(20,60))

    if player_health <= 0:

        over = pygame.font.SysFont(None,70)

        txt = over.render(
            "GAME OVER",
            True,
            RED
        )

        screen.blit(
            txt,
            (WIDTH//2-180,HEIGHT//2)
        )

    pygame.display.flip()

pygame.quit()