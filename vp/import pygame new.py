import pygame
import sys
import os
import random

SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
FPS = 60


PLATFORM_COLOR = (80, 80, 100); KOYU_MOR = (48, 25, 52); BEYAZ = (255, 255, 255)
KIRMIZI = (200, 0, 0); MAVI = (0, 100, 255); ACIK_GRI = (170, 170, 170); KOYU_GRI = (100, 100, 100)
YESIL = (0, 200, 0); SONIC_WAVE_COLOR = (180, 180, 255)


PLAYER_ACC = 0.6; PLAYER_FRICTION = -0.12; PLAYER_GRAVITY = 0.9; PLAYER_JUMP = -22
PLAYER_HEALTH = 100; PLAYER_ENERGY = 100; PLAYER_INVINCIBILITY_DURATION = 1000
BAT_FORM_DRAIN_RATE = 0.4; ENERGY_REGEN_RATE = 0.2; BAT_FLIGHT_SPEED = 6
BAT_ATTACK_COST = 5; BAT_ATTACK_COOLDOWN = 500
ENEMY_HEALTH = 30; ENEMY_DAMAGE = 10; ARROW_DAMAGE = 15; TILE_SIZE = 70; PLAYER_WIDTH = int(TILE_SIZE * 0.8)
PLAYER_HEIGHT = int(TILE_SIZE * 1); 
BAT_WIDTH = int(TILE_SIZE * 0.5); BAT_HEIGHT = int(TILE_SIZE * 0.5)
ENEMY_HIT_FEEDBACK_DURATION = 200


PLATFORM_LAYER = 1
ENEMY_LAYER = 2
BLOOD_ORB_LAYER = 3
PLAYER_LAYER = 4
DOOR_LAYER = 5
EFFECT_LAYER = 6

levels = [
    [ # Seviye 1
        "                                                                                                       ",
        "                                                                                                       ",
        "                                                                                                       ",
        "                                   A                                                                   ",
        "                           A    PPPP                                               E E                 ",
        "                          PP                                                     PPPPPPP               ",
        "                    E                    A   A                                                         ",
        "                   PPPPP             PPPPPP PPP      P                A                                ",
        "       P      F                F                     P  E          PPPP                                ",
        "      PPP      PP                                   PPPPPP                                             ",
        "     PPPPP                                   A                                        E                ",
        "              E  A      E                PPPPP                     F                PPPPP              ",
        "PPPPPPPPP   PPPP P   PPPPPP                        F                                             F     ",
        "                                                                               A                       ", 
        "                                                       PPPPP              PPPPPP                       ",
        "    A         E         P A                        E                 E                        B        ",                                                                                                 
        "PPPPPPPPPPPPPPPPPP  PPPPPPPPPPPPPPPPPPPP  PPPPPPPPPPPPPPPPPPPPPP  PPPPPPPPPPPPPPPPPPPP   PPPPPPPPPPPPPP",
        "PPPPPPPPPPPPPPPPPP  PPPPPPPPPPPPPPPPPPPP  PPPPPPPPPPPPPPPPPPPPPP  PPPPPPPPPPPPPPPPPPPP   PPPPPPPPPPPPPP",
    ],
    [ # Seviye 2
        "                                                                                                   ",
        "                                                                                                   ",
        "    A                             E    A                                                           ",
        "  PPPPP                          PPPPPPP                                                           ",
        "                                                                                                   ",
        "                 E                                                           A                     ",
        "              PPPPPP                                                     PPPPPPP                   ",
        "                                                                                                   ",
        "             PPPPP                        A                     E  E                               ",
        "       E                             PPPPPP                   PPPPPPP                              ",
        "    PPPPP                PPPPP                                                                     ",
        "                                                     E                                             ",
        "                                                  PPPPPP                                           ",
        "PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP",
        "PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP",
    ]
]


# --- YARDIMCI FONKSİYONLAR ---
def get_asset_path(filename):
    script_dir = os.path.dirname(__file__)
    return os.path.join(script_dir, filename)

def draw_bar(surface, x, y, pct, bar_length, bar_height, color):
    if pct < 0:
        pct = 0
    if pct > 100:
        pct = 100
    fill = (pct / 100) * bar_length
    outline_rect = pygame.Rect(x, y, bar_length, bar_height)
    fill_rect = pygame.Rect(x, y, fill, bar_height)
    pygame.draw.rect(surface, color, fill_rect)
    pygame.draw.rect(surface, BEYAZ, outline_rect, 2)

def draw_text(text, font, color, surface, x, y):
    textobj = font.render(text, 1, color)
    textrect = textobj.get_rect()
    textrect.center = (x, y)
    surface.blit(textobj, textrect)

# --- SINIFLAR ---
class Camera:
    def __init__(self, width, height):
        self.camera = pygame.Rect(0, 0, width, height)
        self.width = width
        self.height = height
    def apply(self, entity):
        return entity.rect.move(self.camera.topleft)
    def update(self, target):
        x = -target.rect.centerx + int(SCREEN_WIDTH / 2)
        y = -target.rect.centery + int(SCREEN_HEIGHT / 2)
        x = min(0, x)
        y = min(0, y)
        x = max(-(self.width - SCREEN_WIDTH), x)
        y = max(-(self.height - SCREEN_HEIGHT), y)
        self.camera = pygame.Rect(x, y, self.width, self.height)

class Vampire(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self._layer = PLAYER_LAYER
        self.direction = "RIGHT"
        self.is_walking = False

        try:
            player_img_original_right = pygame.image.load(get_asset_path('player.png')).convert_alpha()
            bat_img_original = pygame.image.load(get_asset_path('bat.png')).convert_alpha()
            bat_flap_img_original = pygame.image.load(get_asset_path('bat_flap.png')).convert_alpha()
            
            player_attack_01 = pygame.image.load(get_asset_path('player_attack_01.png')).convert_alpha()
            player_attack_02 = pygame.image.load(get_asset_path('player_attack_02.png')).convert_alpha()

            self.image_right_stand = pygame.transform.scale(player_img_original_right, (PLAYER_WIDTH, PLAYER_HEIGHT))
            self.walk_images_right = [
                pygame.transform.scale(pygame.image.load(get_asset_path('player_walk_01.png')).convert_alpha(), (PLAYER_WIDTH, PLAYER_HEIGHT)),
                pygame.transform.scale(pygame.image.load(get_asset_path('player_walk_02.png')).convert_alpha(), (PLAYER_WIDTH, PLAYER_HEIGHT)),
                pygame.transform.scale(pygame.image.load(get_asset_path('player_walk_03.png')).convert_alpha(), (PLAYER_WIDTH, PLAYER_HEIGHT))
            ]
            self.attack_images_right = [
                pygame.transform.scale(player_attack_01, (PLAYER_WIDTH, PLAYER_HEIGHT)),
                pygame.transform.scale(player_attack_02, (PLAYER_WIDTH, PLAYER_HEIGHT))
            ]

            self.image_left_stand = pygame.transform.flip(self.image_right_stand, True, False)
            self.walk_images_left = [pygame.transform.flip(img, True, False) for img in self.walk_images_right]
            self.attack_images_left = [pygame.transform.flip(img, True, False) for img in self.attack_images_right]
            
            self.bat_images = [
                pygame.transform.scale(bat_img_original, (BAT_WIDTH, BAT_HEIGHT)),
                pygame.transform.scale(bat_flap_img_original, (BAT_WIDTH, BAT_HEIGHT))
            ]

            self.bat_attack_images_right = [pygame.Surface((BAT_WIDTH, BAT_HEIGHT))]; self.bat_attack_images_right[0].fill((255, 150, 0))
            self.bat_attack_images_left = [pygame.transform.flip(img, True, False) for img in self.bat_attack_images_right]

        except Exception as e:
            print(f"HATA: Oyuncu/Yarasa resmi yüklenemedi - {e}")
            self.image_right_stand = pygame.Surface((PLAYER_WIDTH, PLAYER_HEIGHT))
            self.image_right_stand.fill(KIRMIZI)
            self.image_left_stand = pygame.transform.flip(self.image_right_stand, True, False)
            self.walk_images_right = [self.image_right_stand]
            self.walk_images_left = [self.image_left_stand]
            self.bat_images = [pygame.Surface((BAT_WIDTH, BAT_HEIGHT))]
            self.bat_images[0].fill(BEYAZ)
            
            self.attack_images_right = [self.image_right_stand]
            self.attack_images_left = [self.image_left_stand]
            self.bat_attack_images_right = [pygame.Surface((BAT_WIDTH, BAT_HEIGHT))]; self.bat_attack_images_right[0].fill((255, 150, 0))
            self.bat_attack_images_left = [pygame.transform.flip(img, True, False) for img in self.bat_attack_images_right]

        self.image = self.image_right_stand
        self.rect = self.image.get_rect()
        
        self.animation_index = 0
        self.animation_speed = 0.2
        self.bat_animation_speed = 0.15
        self.attack_animation_speed = 0.3

        self.pos = pygame.math.Vector2(x, y)
        self.vel = pygame.math.Vector2(0, 0)
        self.acc = pygame.math.Vector2(0, 0)
        self.rect.topleft = self.pos

        self.health = PLAYER_HEALTH
        self.energy = PLAYER_ENERGY
        self.invincible = False
        self.last_hit_time = 0
        self.in_bat_form = False
        self.on_ground = False
        self.last_bat_attack = 0

        self.attacking_human_form = False
        self.last_human_attack = 0
        self.attack_duration = 300
    
    def transform(self):
        if self.energy > 0 or self.in_bat_form:
            self.in_bat_form = not self.in_bat_form
            self.vel.x, self.vel.y = 0, 0
            self.attacking_human_form = False
    
    def jump(self):
        if self.on_ground and not self.in_bat_form and not self.attacking_human_form:
            self.vel.y = PLAYER_JUMP
    
    def attack(self):
        now = pygame.time.get_ticks()
        if not self.in_bat_form:
            if not self.attacking_human_form and now - self.last_human_attack > 400:
                self.attacking_human_form = True
                self.last_human_attack = now
                self.animation_index = 0
                hit_box = Attack(self.rect.centerx, self.rect.centery, self.direction)
                all_sprites.add(hit_box)
                attacks.add(hit_box)
        else:
            if self.energy >= BAT_ATTACK_COST and now - self.last_bat_attack > BAT_ATTACK_COOLDOWN:
                self.last_bat_attack = now
                self.energy -= BAT_ATTACK_COST
                attack_direction_val = 1 if self.direction == "RIGHT" else -1
                wave = SonicWave(self.rect.center, attack_direction_val)
                all_sprites.add(wave)
                player_projectiles.add(wave)
                
    def update(self, platforms, player, level_width, level_height):
        keys = pygame.key.get_pressed()
        now = pygame.time.get_ticks()

        if self.invincible and now - self.last_hit_time > PLAYER_INVINCIBILITY_DURATION:
            self.invincible = False
        
        if self.in_bat_form:
            if abs(self.vel.x) > 0 or abs(self.vel.y) > 0:
                self.animation_index += self.bat_animation_speed
                if self.animation_index >= len(self.bat_images):
                    self.animation_index = 0
            else:
                self.animation_index = 0
            self.image = self.bat_images[int(self.animation_index)]
            
            self.energy -= BAT_FORM_DRAIN_RATE
            if self.energy <= 0:
                self.energy = 0
                self.in_bat_form = False
            
            self.vel.x = ((keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])) * BAT_FLIGHT_SPEED
            self.vel.y = ((keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])) * BAT_FLIGHT_SPEED
            
            if (keys[pygame.K_RIGHT] or keys[pygame.K_d]):
                self.direction = "RIGHT"
            elif (keys[pygame.K_LEFT] or keys[pygame.K_a]):
                self.direction = "LEFT"

            self.pos.x += self.vel.x
            self.rect.centerx = round(self.pos.x)
            for p in platforms:
                if self.rect.colliderect(p.rect):
                    if self.vel.x > 0: self.rect.right = p.rect.left
                    if self.vel.x < 0: self.rect.left = p.rect.right
                    self.pos.x = self.rect.centerx

            self.pos.y += self.vel.y
            self.rect.centery = round(self.pos.y)
            for p in platforms:
                if self.rect.colliderect(p.rect):
                    if self.vel.y > 0: self.rect.bottom = p.rect.top
                    if self.vel.y < 0: self.rect.top = p.rect.bottom
                    self.pos.y = self.rect.centery
        else: # Normal Form
            self.acc = pygame.math.Vector2(0, PLAYER_GRAVITY)

            if self.attacking_human_form:
                self.acc.x = 0
                self.vel.x = 0
            else:
                moving_left = keys[pygame.K_LEFT] or keys[pygame.K_a]
                moving_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
                
                if moving_left:
                    self.acc.x = -PLAYER_ACC
                    self.direction = "LEFT"
                if moving_right:
                    self.acc.x = PLAYER_ACC
                    self.direction = "RIGHT"
                
                if moving_left and moving_right:
                    self.acc.x = 0

            self.vel.x += self.acc.x + self.vel.x * PLAYER_FRICTION
            if abs(self.vel.x) < 0.1:
                self.vel.x = 0
            self.vel.y += self.acc.y
            if self.vel.y > 25:
                self.vel.y = 25

            self.pos.x += self.vel.x
            self.rect.centerx = round(self.pos.x)
            for p in platforms:
                if self.rect.colliderect(p.rect):
                    if self.vel.x > 0: self.rect.right = p.rect.left
                    if self.vel.x < 0: self.rect.left = p.rect.right
                    self.pos.x = self.rect.centerx
            
            self.pos.y += self.vel.y
            self.rect.centery = round(self.pos.y)
            self.on_ground = False
            for p in platforms:
                if self.rect.colliderect(p.rect):
                    if self.vel.y > 0:
                        self.rect.bottom = p.rect.top
                        self.on_ground = True
                        self.vel.y = 0
                    if self.vel.y < 0:
                        self.rect.top = p.rect.bottom
                        self.vel.y = 0
                    self.pos.y = self.rect.centery

            if self.on_ground:
                self.energy = min(PLAYER_ENERGY, self.energy + ENERGY_REGEN_RATE)
            
            

            

            if self.attacking_human_form:
                self.animation_index += self.attack_animation_speed
                current_anim_list = self.attack_images_right if self.direction == "RIGHT" else self.attack_images_left
                
                
                if self.animation_index >= len(current_anim_list):
                    self.attacking_human_form = False
                   
                else:
                   
                    self.image = current_anim_list[int(self.animation_index)]
            
            else: 
                if abs(self.vel.x) > 0:
                    self.animation_index += self.animation_speed
                    if self.direction == "RIGHT":
                        if self.animation_index >= len(self.walk_images_right):
                            self.animation_index = 0
                        self.image = self.walk_images_right[int(self.animation_index)]
                    else:
                        if self.animation_index >= len(self.walk_images_left):
                            self.animation_index = 0
                        self.image = self.walk_images_left[int(self.animation_index)]
                else:
                    self.animation_index = 0
                    if self.direction == "RIGHT":
                        self.image = self.image_right_stand
                    else:
                        self.image = self.image_left_stand
        
        if self.rect.left < 0:
            self.rect.left = 0
            self.pos.x = self.rect.centerx
        if self.rect.right > level_width:
            self.rect.right = level_width
            self.pos.x = self.rect.centerx
        if self.rect.top < 0:
            self.rect.top = 0
            self.pos.y = self.rect.centery
        if self.rect.bottom > level_height:
            self.health = 0

class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, width_in_tiles):
        super().__init__(); self._layer = PLATFORM_LAYER
        try:
            tile_image = pygame.image.load(get_asset_path('platform.png')).convert_alpha()
            tile_image = pygame.transform.smoothscale(tile_image, (TILE_SIZE + 1, TILE_SIZE))
        except Exception as e: print(f"Hata: Platform resmi yüklenemedi ('platform.png') - {e}"); tile_image = pygame.Surface((TILE_SIZE, TILE_SIZE)); tile_image.fill(PLATFORM_COLOR)
        width_px = width_in_tiles * TILE_SIZE; height_px = TILE_SIZE
        self.image = pygame.Surface((width_px, height_px), pygame.SRCALPHA); self.image.fill((0,0,0,0))
        for i in range(width_in_tiles): self.image.blit(tile_image, (i * TILE_SIZE, 0))
        self.rect = self.image.get_rect(); self.rect.topleft = (x, y); self.mask = pygame.mask.from_surface(self.image)
    def update(self, *args): pass

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self._layer = ENEMY_LAYER
        self.speedx = 2
        self.patrol_range = 80
        self.initial_x = x
        self.health = ENEMY_HEALTH
        self.attack_cooldown = 1500  
        self.last_attack_time = pygame.time.get_ticks()
        self.is_attacking = False
        self.animation_index = 0
        self.attack_animation_speed = 0.1  

        enemy_size = int(TILE_SIZE * 0.8)
        try:
            enemy_img_original = pygame.image.load(get_asset_path('enemy.png')).convert_alpha()
            self.original_image_right = pygame.transform.scale(enemy_img_original, (enemy_size, enemy_size))
            self.original_image_left = pygame.transform.flip(self.original_image_right, True, False)
            
            enemy_attack_img = pygame.image.load(get_asset_path('enemy_attack_01.png')).convert_alpha()
            self.attack_images_right = [
                pygame.transform.scale(enemy_attack_img, (enemy_size, enemy_size))
            ]
            self.attack_images_left = [pygame.transform.flip(img, True, False) for img in self.attack_images_right]
        except Exception as e:
            print(f"HATA: Düşman resmi yüklenemedi - {e}")
            self.original_image_right = pygame.Surface((enemy_size, enemy_size))
            self.original_image_right.fill(BEYAZ)
            self.original_image_left = self.original_image_right.copy()
            self.attack_images_right = [self.original_image_right]
            self.attack_images_left = [self.original_image_left]
            
        self.image = self.original_image_right.copy()
        self.rect = self.image.get_rect()
        self.mask = pygame.mask.from_surface(self.image)
        self.pos = pygame.math.Vector2(x, y)
        self.rect.topleft = self.pos
        self.last_hit_time = -ENEMY_HIT_FEEDBACK_DURATION
        self.vel = pygame.math.Vector2(0, 0)
    
    def update(self, platforms, player, level_width, level_height):
        now = pygame.time.get_ticks()
        
        distance_to_player = pygame.math.Vector2(player.rect.center).distance_to(self.rect.center)
        
        
        if player.rect.centerx < self.rect.centerx:
            self.direction = "LEFT"
        else:
            self.direction = "RIGHT"
            
        if distance_to_player < TILE_SIZE * 1.3 and now - self.last_attack_time > self.attack_cooldown:
            self.is_attacking = True
            self.last_attack_time = now
            self.animation_index = 0
            
        if self.is_attacking:
            self.speedx = 0 
            current_anim_list = self.attack_images_right if self.direction == "RIGHT" else self.attack_images_left
            self.animation_index += self.attack_animation_speed
            if self.animation_index >= len(current_anim_list):
                self.animation_index = 0
                self.is_attacking = False
                if self.direction == "RIGHT": 
                    self.speedx = 2
                else:
                    self.speedx = -2
            self.image = current_anim_list[int(self.animation_index)]
        else:
            base_image = self.original_image_right if self.direction == "RIGHT" else self.original_image_left
            self.image = base_image.copy()
            self.pos.x += self.speedx
        
        self.mask = pygame.mask.from_surface(self.image)
        if pygame.time.get_ticks() - self.last_hit_time < ENEMY_HIT_FEEDBACK_DURATION:
            self.image.fill(KIRMIZI, special_flags=pygame.BLEND_RGB_ADD)
        
        if not self.is_attacking and abs(self.pos.x - self.initial_x) >= self.patrol_range:
            self.speedx *= -1
        
        self.vel.y += PLAYER_GRAVITY
        self.pos.y += self.vel.y
        self.rect.topleft = self.pos
        
        for p in platforms:
            if pygame.sprite.collide_mask(self, p) and self.vel.y > 0:
                self.rect.bottom = p.rect.top
                self.pos.y = self.rect.y
                self.vel.y = 0

    def take_damage(self):
        self.health -= 20
        self.last_hit_time = pygame.time.get_ticks()

class BloodOrb(pygame.sprite.Sprite):
    def __init__(self, center_pos):
        super().__init__(); self._layer = BLOOD_ORB_LAYER
        try: orb_img_original = pygame.image.load(get_asset_path('blood_orb.png')).convert_alpha(); self.image = pygame.transform.scale(orb_img_original, (20, 20))
        except Exception as e: print(f"HATA: Kan küresi resmi yüklenemedi - {e}"); self.image = pygame.Surface((20, 20)); self.image.fill(KIRMIZI)
        self.rect = self.image.get_rect(); self.rect.center = center_pos
    def update(self, *args): pass

class Attack(pygame.sprite.Sprite):
    def __init__(self, x, y, direction):
        super().__init__(); self._layer = EFFECT_LAYER
        attack_width = int(TILE_SIZE * 1.5); attack_height = int(TILE_SIZE * 0.8)
        try: original_image = pygame.image.load(get_asset_path('attack_slash.png')).convert_alpha(); self.image_right = pygame.transform.scale(original_image, (attack_width, attack_height))
        except Exception as e: print(f"HATA: Saldırı resmi yüklenemedi - {e}"); self.image_right = pygame.Surface((50,20)); self.image_right.fill((255,100,100))
        self.image_left = pygame.transform.flip(self.image_right, True, False)
        if direction == "RIGHT": self.image = self.image_right; self.rect = self.image.get_rect(); self.rect.centery = y; self.rect.left = x
        else: self.image = self.image_left; self.rect = self.image.get_rect(); self.rect.centery = y; self.rect.right = x
        self.mask = pygame.mask.from_surface(self.image); self.lifetime = 150; self.creation_time = pygame.time.get_ticks()
    def update(self, *args):
        if pygame.time.get_ticks() - self.creation_time > self.lifetime: self.kill()

class Arrow(pygame.sprite.Sprite):
    def __init__(self, x, y, direction):
        super().__init__(); self._layer = EFFECT_LAYER; self.speedx = 7 * direction
        arrow_width = int(TILE_SIZE * 0.75); arrow_height = int(TILE_SIZE * 0.25)
        try:
            original_image = pygame.image.load(get_asset_path('arrow.png')).convert_alpha(); self.image = pygame.transform.scale(original_image, (arrow_width, arrow_height))
            if direction == -1: self.image = pygame.transform.flip(self.image, True, False)
        except Exception as e: print(f"HATA: Ok resmi yüklenemedi - {e}"); self.image = pygame.Surface((30,10)); self.image.fill(BEYAZ)
        self.rect = self.image.get_rect(); self.rect.center = (x, y); self.mask = pygame.mask.from_surface(self.image)
        self.lifetime = 3000; self.creation_time = pygame.time.get_ticks()
    def update(self, *args):
        self.rect.x += self.speedx
        if pygame.time.get_ticks() - self.creation_time > self.lifetime: self.kill()

class Archer(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self._layer = ENEMY_LAYER
        self.health = ENEMY_HEALTH
        self.attack_cooldown = 2400
        self.last_shot_time = 0
        self.direction = 1
        self.attack_range = 800
        archer_width = TILE_SIZE
        archer_height = int(TILE_SIZE * 1.5)
        try:
            archer_img = pygame.image.load(get_asset_path('archer.png')).convert_alpha()
            self.original_image_right = pygame.transform.scale(archer_img, (archer_width, archer_height))
            self.original_image_left = pygame.transform.flip(self.original_image_right, True, False)
        except Exception as e:
            print(f"HATA: Okçu resmi yüklenemedi - {e}")
            self.original_image_right = pygame.Surface((archer_width, archer_height))
            self.original_image_right.fill((0, 150, 0))
            self.original_image_left = self.original_image_right.copy()
        self.image = self.original_image_right.copy()
        self.rect = self.image.get_rect()
        self.mask = pygame.mask.from_surface(self.image)
        self.pos = pygame.math.Vector2(x, y)
        self.rect.topleft = self.pos
        self.vel = pygame.math.Vector2(0, 0)
        self.on_ground = False
        self.last_hit_time = -ENEMY_HIT_FEEDBACK_DURATION

    
    def update(self, platforms, player, level_width, level_height):
        now = pygame.time.get_ticks()
        self.vel.y += PLAYER_GRAVITY
        self.pos.y += self.vel.y
        self.rect.y = round(self.pos.y)
        self.on_ground = False
        for p in platforms:
            if pygame.sprite.collide_mask(self, p) and self.vel.y > 0:
                self.rect.bottom = p.rect.top
                self.pos.y = self.rect.y
                self.vel.y = 0
                self.on_ground = True
        
        if self.on_ground:
            if player.rect.centerx < self.rect.centerx:
                self.direction = -1
            else:
                self.direction = 1
        
        base_image = self.original_image_right if self.direction == 1 else self.original_image_left
        self.image = base_image.copy()
        self.mask = pygame.mask.from_surface(self.image)
        
        if now - self.last_hit_time < ENEMY_HIT_FEEDBACK_DURATION:
            self.image.fill(KIRMIZI, special_flags=pygame.BLEND_RGB_ADD)
            
        if self.on_ground:
            distance_to_player = pygame.math.Vector2(player.rect.center).distance_to(self.rect.center)
            if distance_to_player <= self.attack_range and now - self.last_shot_time > self.attack_cooldown:
                self.last_shot_time = now
                arrow_spawn_pos = self.rect.center
                new_arrow = Arrow(arrow_spawn_pos[0], arrow_spawn_pos[1], self.direction)
                all_sprites.add(new_arrow)
                enemy_projectiles.add(new_arrow)

    def take_damage(self):
        self.health -= 20
        self.last_hit_time = pygame.time.get_ticks()

class FlyingEnemy(pygame.sprite.Sprite):
     def __init__(self, x, y):
        super().__init__()
        self._layer = ENEMY_LAYER
        self.health = 60 # Daha zayıf
        self.speed = 2.5
        self.detection_radius = 400 
        self.attack_damage = 5

        try:
            img_original = pygame.image.load(get_asset_path('imp.png')).convert_alpha()
            self.image_right = pygame.transform.scale(img_original, (TILE_SIZE, TILE_SIZE // 2))
            self.image_left = pygame.transform.flip(self.image_right, True, False)
        except Exception as e:
            print(f"HATA: Uçan düşman resmi yüklenemedi - {e}")
            self.image_right = pygame.Surface((TILE_SIZE, TILE_SIZE // 2)); self.image_right.fill((150, 50, 150))
            self.image_left = self.image_right.copy()
            
        self.image = self.image_right
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(x, y)
        self.last_hit_time = -ENEMY_HIT_FEEDBACK_DURATION

     def update(self, platforms, player, level_width, level_height):
        distance_to_player = self.pos.distance_to(player.pos)
        
        if distance_to_player < self.detection_radius:
            direction_vector = (player.pos - self.pos).normalize()
            self.pos += direction_vector * self.speed
            self.rect.center = self.pos
        
        
        if player.rect.centerx < self.rect.centerx:
            self.image = self.image_left.copy() 
        else:
            self.image = self.image_right.copy() 
            
        
        if pygame.time.get_ticks() - self.last_hit_time < ENEMY_HIT_FEEDBACK_DURATION:
            self.image.fill(KIRMIZI, special_flags=pygame.BLEND_RGB_ADD)

     def take_damage(self):
        self.health -= 40
        self.last_hit_time = pygame.time.get_ticks()

class Troll(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self._layer = ENEMY_LAYER
        self.health = 150
        self.attack_damage = 25

        troll_width = TILE_SIZE * 2.5
        troll_height = TILE_SIZE * 3

        try:
            
            img_original = pygame.image.load(get_asset_path('troll.png')).convert_alpha()
            self.original_image_right = pygame.transform.scale(img_original, (troll_width, troll_height))
            self.original_image_left = pygame.transform.flip(self.original_image_right, True, False)

            
            attack_frame_1 = pygame.image.load(get_asset_path('troll_attack_01.png')).convert_alpha()
            attack_frame_2 = pygame.image.load(get_asset_path('troll_attack_02.png')).convert_alpha()
            self.attack_images_right = [
                pygame.transform.scale(attack_frame_1, (troll_width, troll_height)),
                pygame.transform.scale(attack_frame_2, (troll_width, troll_height))
            ]
            self.attack_images_left = [pygame.transform.flip(img, True, False) for img in self.attack_images_right]

        except Exception as e:
            print(f"HATA: Troll görselleri yüklenemedi - {e}")
            self.original_image_right = pygame.Surface((troll_width, troll_height)); self.original_image_right.fill((50, 80, 50))
            self.original_image_left = self.original_image_right.copy()
            self.attack_images_right = [self.original_image_right] 
            self.attack_images_left = [self.original_image_left]
            
        self.image = self.original_image_right.copy()
        self.rect = self.image.get_rect()
        self.pos = pygame.math.Vector2(x, y)
        self.rect.bottomleft = self.pos
        self.vel = pygame.math.Vector2(0, 0)
        self.last_hit_time = -ENEMY_HIT_FEEDBACK_DURATION

        
        self.is_attacking = False
        self.attack_cooldown = 1500 
        self.last_attack = 0
        self.animation_index = 0
        self.animation_speed = 0.25 

    def update(self, platforms, player, level_width, level_height):
        now = pygame.time.get_ticks()

        
        if self.is_attacking and self.animation_index >= len(self.attack_images_right):
            self.is_attacking = False
            self.animation_index = 0

        
        distance_to_player = self.pos.distance_to(player.pos)
        if not self.is_attacking and distance_to_player < TILE_SIZE * 1 and now - self.last_attack > self.attack_cooldown:
            self.is_attacking = True
            self.last_attack = now
            self.animation_index = 0
        
        
        if pygame.time.get_ticks() - self.last_hit_time < ENEMY_HIT_FEEDBACK_DURATION:
            self.image.fill(KIRMIZI, special_flags=pygame.BLEND_RGB_ADD)
        elif self.is_attacking:
            
            self.animation_index += self.animation_speed
            if player.rect.centerx < self.rect.centerx:
                self.image = self.attack_images_left[int(self.animation_index) % len(self.attack_images_left)]
            else:
                self.image = self.attack_images_right[int(self.animation_index) % len(self.attack_images_right)]
        else:
            
            if player.rect.centerx < self.rect.centerx:
                self.image = self.original_image_left.copy()
            else:
                self.image = self.original_image_right.copy()

        
        if not self.is_attacking:
            self.vel.y += PLAYER_GRAVITY
            self.pos.y += self.vel.y
            self.rect.bottomleft = self.pos
            
            for p in platforms:
                if self.rect.colliderect(p.rect) and self.vel.y > 0:
                    self.rect.bottom = p.rect.top
                    self.pos.y = self.rect.bottom
                    self.vel.y = 0

    def take_damage(self):
        self.health -= 20 
        self.last_hit_time = pygame.time.get_ticks()        

class ExitDoor(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__(); self._layer = DOOR_LAYER
        try:
            door_img_original = pygame.image.load(get_asset_path('door.png')).convert_alpha()
            door_height = TILE_SIZE * 3.5
            original_width, original_height = door_img_original.get_size()
            aspect_ratio = original_width / original_height
            door_width = int(door_height * aspect_ratio)
            self.image = pygame.transform.scale(door_img_original, (door_width, door_height))
        except Exception as e:
            print(f"HATA: Kapı resmi yüklenemedi ('door.png') - {e}"); self.image = pygame.Surface((TILE_SIZE * 2, TILE_SIZE * 1)); self.image.fill(BEYAZ)
        self.rect = self.image.get_rect(); self.rect.bottomleft = (x, y)
    def update(self, *args): pass

class SonicWave(pygame.sprite.Sprite):
    def __init__(self, center_pos, direction):
        super().__init__(); self._layer = EFFECT_LAYER
        self.image = pygame.Surface((25, 25), pygame.SRCALPHA)
        pygame.draw.circle(self.image, SONIC_WAVE_COLOR, (12, 12), 12, 2)
        self.rect = self.image.get_rect(center=center_pos)
        self.speedx = 10 * direction
        self.lifetime = 800; self.creation_time = pygame.time.get_ticks()
    def update(self, *args):
        self.rect.x += self.speedx
        if pygame.time.get_ticks() - self.creation_time > self.lifetime: self.kill()


pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT)); pygame.display.set_caption("Gece Kanatları")
clock = pygame.time.Clock(); font_title = pygame.font.Font(None, 90); font_button = pygame.font.Font(None, 74); font_ui = pygame.font.Font(None, 40)


try:
    background_image = pygame.transform.scale(pygame.image.load(get_asset_path('background.jpg')).convert(), (SCREEN_WIDTH, SCREEN_HEIGHT))
except Exception as e:
    print(f"Hata: Arka plan resmi yüklenemedi - {e}")
    background_image = None

 

all_sprites = pygame.sprite.LayeredUpdates()
platforms = pygame.sprite.Group(); enemies = pygame.sprite.Group()
attacks = pygame.sprite.Group(); blood_orbs = pygame.sprite.Group(); enemy_projectiles = pygame.sprite.Group()
player_projectiles = pygame.sprite.Group(); door_group = pygame.sprite.GroupSingle()

def draw_background():
    if background_image:
        screen.blit(background_image, (0, 0))
    else:
        screen.fill(KOYU_MOR)

def main_menu():
    while True:
        draw_background()
        draw_text('Gece Kanatları', font_title, BEYAZ, screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 4); mx, my = pygame.mouse.get_pos()
        button_start = pygame.Rect(SCREEN_WIDTH / 2 - 150, SCREEN_HEIGHT / 2 - 25, 300, 50); button_quit = pygame.Rect(SCREEN_WIDTH / 2 - 150, SCREEN_HEIGHT / 2 + 50, 300, 50)
        if button_start.collidepoint((mx, my)): pygame.draw.rect(screen, ACIK_GRI, button_start, border_radius=10)
        else: pygame.draw.rect(screen, KOYU_GRI, button_start, border_radius=10)
        if button_quit.collidepoint((mx, my)): pygame.draw.rect(screen, ACIK_GRI, button_quit, border_radius=10)
        else: pygame.draw.rect(screen, KOYU_GRI, button_quit, border_radius=10)
        draw_text('Basla', font_button, BEYAZ, screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2); draw_text('Cikis', font_button, BEYAZ, screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 75)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if button_start.collidepoint((mx, my)): return "game_loop"
                if button_quit.collidepoint((mx, my)): pygame.quit(); sys.exit()
        pygame.display.flip(); clock.tick(FPS)

def pause_menu():
    while True:
        draw_background()
        draw_text('DURDURULDU', font_title, BEYAZ, screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 4); mx, my = pygame.mouse.get_pos()
        button_resume = pygame.Rect(SCREEN_WIDTH / 2 - 150, SCREEN_HEIGHT / 2 - 25, 300, 50); button_main_menu = pygame.Rect(SCREEN_WIDTH / 2 - 150, SCREEN_HEIGHT / 2 + 50, 300, 50)
        if button_resume.collidepoint((mx, my)): pygame.draw.rect(screen, ACIK_GRI, button_resume, border_radius=10)
        else: pygame.draw.rect(screen, KOYU_GRI, button_resume, border_radius=10)
        if button_main_menu.collidepoint((mx, my)): pygame.draw.rect(screen, ACIK_GRI, button_main_menu, border_radius=10)
        else: pygame.draw.rect(screen, KOYU_GRI, button_main_menu, border_radius=10)
        draw_text('Devam Et', font_button, BEYAZ, screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2); draw_text('Ana Menu', font_button, BEYAZ, screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 75)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: return "resume"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if button_resume.collidepoint((mx, my)): return "resume"
                if button_main_menu.collidepoint((mx, my)): return "main_menu"
        pygame.display.flip(); clock.tick(FPS)

def level_complete_screen(is_last_level):
    while True:
        draw_background()
        mx, my = pygame.mouse.get_pos()
        if is_last_level:
            draw_text("OYUNU BITIRDIN!", font_title, YESIL, screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 3)
            button_main = pygame.Rect(SCREEN_WIDTH / 2 - 150, SCREEN_HEIGHT / 2, 300, 50)
            if button_main.collidepoint(mx, my): pygame.draw.rect(screen, ACIK_GRI, button_main, border_radius=10)
            else: pygame.draw.rect(screen, KOYU_GRI, button_main, border_radius=10)
            draw_text('Ana Menu', font_button, BEYAZ, screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 25)
        else:
            draw_text("Seviye Bitti!", font_title, YESIL, screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 4)
            button_next = pygame.Rect(SCREEN_WIDTH / 2 - 150, SCREEN_HEIGHT / 2 - 25, 300, 50)
            button_main = pygame.Rect(SCREEN_WIDTH / 2 - 150, SCREEN_HEIGHT / 2 + 50, 300, 50)
            if button_next.collidepoint(mx, my): pygame.draw.rect(screen, ACIK_GRI, button_next, border_radius=10)
            else: pygame.draw.rect(screen, KOYU_GRI, button_next, border_radius=10)
            if button_main.collidepoint(mx, my): pygame.draw.rect(screen, ACIK_GRI, button_main, border_radius=10)
            else: pygame.draw.rect(screen, KOYU_GRI, button_main, border_radius=10)
            draw_text('Sonraki Seviye', font_button, BEYAZ, screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2); draw_text('Ana Menu', font_button, BEYAZ, screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 75)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = pygame.mouse.get_pos()
                if not is_last_level and button_next.collidepoint((mx, my)): return "next_level"
                if button_main.collidepoint((mx, my)): return "main_menu"
        pygame.display.flip(); clock.tick(FPS)

def game_loop(level_map_data, current_level_idx):
    
    all_sprites.empty(); platforms.empty(); enemies.empty(); attacks.empty(); blood_orbs.empty(); enemy_projectiles.empty(); player_projectiles.empty(); door_group.empty()
    
    level_width = len(level_map_data[0]) * TILE_SIZE
    level_height = len(level_map_data) * TILE_SIZE

    
    player_spawn_pos = (100, 400) 
    for row, data in enumerate(level_map_data):
        for col, tile in enumerate(data):
            if tile == 'S':
                player_spawn_pos = (col * TILE_SIZE, row * TILE_SIZE)
                
    player = Vampire(player_spawn_pos[0], player_spawn_pos[1])
    all_sprites.add(player)
    
    
    for row, data in enumerate(level_map_data):
        for col, tile in enumerate(data):
            x, y = col * TILE_SIZE, row * TILE_SIZE
            if tile == 'E':
                enemy = Enemy(x,y); enemies.add(enemy); all_sprites.add(enemy)
            elif tile == 'A':
                archer = Archer(x,y); enemies.add(archer); all_sprites.add(archer)
            elif tile == 'F':
                flying_enemy = FlyingEnemy(x, y); enemies.add(flying_enemy); all_sprites.add(flying_enemy)
            elif tile == 'B':
                troll = Troll(x, y); enemies.add(troll); all_sprites.add(troll)
    
    
    for row, data in enumerate(level_map_data):
        start_col = -1
        for col, tile in enumerate(data):
            if tile == 'P' and start_col == -1: start_col = col
            if tile != 'P' and start_col != -1:
                platform = Platform(start_col * TILE_SIZE, row * TILE_SIZE, col - start_col)
                platforms.add(platform); all_sprites.add(platform)
                start_col = -1
        if start_col != -1:
            platform = Platform(start_col * TILE_SIZE, row * TILE_SIZE, len(data) - start_col)
            platforms.add(platform); all_sprites.add(platform)

    door = ExitDoor(level_width - (TILE_SIZE * 5), level_height - TILE_SIZE)
    door_group.add(door); all_sprites.add(door)
    
    camera = Camera(level_width, level_height)
    game_over = False; enemies_cleared = False
    
    
    while True:
        clock.tick(FPS)
        event_list = pygame.event.get()
        
        
        for event in event_list:
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not game_over: player.attack()
            if event.type == pygame.KEYDOWN:
                if not game_over:
                    if event.key in (pygame.K_UP, pygame.K_w, pygame.K_SPACE): player.jump()
                    if event.key == pygame.K_LSHIFT: player.transform()
                    if event.key == pygame.K_ESCAPE:
                        if pause_menu() == "main_menu": return "main_menu"
        
        
        if game_over:
            draw_background()
            draw_text("Oyun Bitti", font_title, KIRMIZI, screen, SCREEN_WIDTH/2, SCREEN_HEIGHT/3)
            mx, my = pygame.mouse.get_pos(); button_restart = pygame.Rect(SCREEN_WIDTH / 2 - 150, SCREEN_HEIGHT / 2, 300, 50)
            if button_restart.collidepoint((mx, my)): pygame.draw.rect(screen, ACIK_GRI, button_restart, border_radius=10)
            else: pygame.draw.rect(screen, KOYU_GRI, button_restart, border_radius=10)
            draw_text('Yeniden Dene', font_button, BEYAZ, screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 25)
            for event in event_list:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if button_restart.collidepoint((mx, my)): return "restart_level"
            pygame.display.flip(); continue

        
        all_sprites.update(platforms, player, level_width, level_height)
        camera.update(player)
        
        
        if not enemies_cleared and len(enemies) == 0:
            enemies_cleared = True
        
        if enemies_cleared and pygame.sprite.spritecollide(player, door_group, False):
            return "level_complete"

        
        for enemy in enemies:
            if isinstance(enemy, Troll) and not enemy.is_attacking: continue
            if not player.invincible and pygame.sprite.collide_mask(player, enemy):
                damage = enemy.attack_damage if hasattr(enemy, 'attack_damage') else ENEMY_DAMAGE
                player.health -= damage
                player.invincible = True
                player.last_hit_time = pygame.time.get_ticks()
                break
        
        arrow_hits = pygame.sprite.spritecollide(player, enemy_projectiles, True, pygame.sprite.collide_mask)
        if arrow_hits and not player.invincible:
            player.health -= ARROW_DAMAGE
            player.invincible = True
            player.last_hit_time = pygame.time.get_ticks()

         
        trolls = pygame.sprite.Group(e for e in enemies if isinstance(e, Troll))
        for troll in trolls:
            distance_to_player = troll.pos.distance_to(player.pos)
            
            if troll.is_attacking and not player.invincible and distance_to_player < TILE_SIZE * 5:
                player.health -= troll.attack_damage
                player.invincible = True
                player.last_hit_time = pygame.time.get_ticks()
           

        if player.health <= 0:
            game_over = True
        
        # Düşmanın Hasar Alması
        player_hits = pygame.sprite.groupcollide(enemies, attacks, False, True, pygame.sprite.collide_mask)
        for enemy in player_hits:
            enemy.take_damage()
            if enemy.health <= 0:
                if random.random() > 0.5:
                    orb = BloodOrb(enemy.rect.center)
                    blood_orbs.add(orb); all_sprites.add(orb)
                enemy.kill()
        
        bat_hits = pygame.sprite.groupcollide(enemies, player_projectiles, False, True)
        for enemy in bat_hits:
            enemy.take_damage()
            if enemy.health <= 0:
                if random.random() > 0.5:
                    orb = BloodOrb(enemy.rect.center)
                    blood_orbs.add(orb); all_sprites.add(orb)
                enemy.kill()
        
        collected_orbs = pygame.sprite.spritecollide(player, blood_orbs, True)
        for orb in collected_orbs:
            player.health = min(PLAYER_HEALTH, player.health + 15)
        
        
        draw_background()
        for sprite in all_sprites:
            screen.blit(sprite.image, camera.apply(sprite))
        
        
        draw_bar(screen, 20, 20, player.health, 150, 20, KIRMIZI)
        draw_bar(screen, 20, 45, player.energy, 150, 15, MAVI)
        draw_text(f'Kalan Dusman: {len(enemies)}', font_ui, BEYAZ, screen, SCREEN_WIDTH - 150, 25)
        if enemies_cleared:
            draw_text("KAPI ACILDI! CIKISA GIT!", font_ui, YESIL, screen, SCREEN_WIDTH / 2, 50)
        
        pygame.display.flip()


state = "main_menu"
current_level_index = 0
while True:
    if state == "main_menu":
        current_level_index = 0
        state = main_menu()
    
    if state == "game_loop" or state == "restart_level":
        if state == "restart_level":
            pass
        state = game_loop(levels[current_level_index], current_level_index)

    if state == "level_complete":
        current_level_index += 1
        is_last = current_level_index >= len(levels)
        choice = level_complete_screen(is_last)
        if choice == "next_level":
            state = "game_loop"
        else: 
            state = "main_menu"