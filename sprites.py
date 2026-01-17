# 本文件定义了游戏中所有核心实体类：Player（玩家）、Bullet（子弹）、Enemy（普通敌人）、Boss（Boss敌人）及Platform（平台），
# 并实现了它们的移动、碰撞、装备、射击与受伤逻辑。

import pygame
import math
from settings import *
import assets

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.animation_timer = 0
        self.current_frame = 0
        self.image = assets.assets.player_sprites['normal_idle_right'][0]
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
        self.vel_y = 0
        self.on_ground = False
        self.facing_right = True
        self.has_armor = False
        self.armor_value = 0
        self.max_armor_value = 0
        self.has_gun = False
        self.health = PLAYER_HEALTH
        self.max_health = PLAYER_HEALTH
        
    def equip_armor(self):
        if not self.has_armor:
            self.has_armor = True
            # Update image to current state immediately
            self.update_image_state()
            
            # Give Armor Value instead of Health
            self.max_armor_value = 100
            self.armor_value = 100
            
            # Adjust rect for size change
            old_center = self.rect.center
            self.rect = self.image.get_rect()
            self.rect.center = old_center
            
    def take_damage(self, amount):
        if self.armor_value > 0:
            self.armor_value -= amount
            if self.armor_value < 0:
                # Excess damage spills over to health
                self.health += self.armor_value # armor_value is negative here
                self.armor_value = 0
        else:
            self.health -= amount
            
    def equip_gun(self):
        self.has_gun = True
        self.update_image_state()

    def update_image_state(self):
        # Determine current state key prefix
        prefix = ""
        if self.has_armor and self.has_gun: prefix = "armor_gun_"
        elif self.has_armor: prefix = "armor_"
        elif self.has_gun: prefix = "gun_"
        else: prefix = "normal_"
        
        direction = 'right' if self.facing_right else 'left'
        action = 'walk' if self.current_frame > 0 else 'idle' # Heuristic, but better handled in update loop
        # Actually, we should just update the current image based on current frame/action
        # But this method is called when equipment changes, likely when idle or moving
        # Let's just reset to idle frame of new state to be safe, or keep frame index
        
        # We'll let the main update loop handle the frame switching, 
        # but we need to update the image immediately to show feedback
        pass # The update loop runs every frame, so it will pick up the change instantly

    def update(self, keys, platforms):
        # Movement
        dx = 0
        speed = PLAYER_SPEED + (ARMORED_SPEED_BONUS if self.has_armor else 0)
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -speed
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = speed
            self.facing_right = True
            
        # Animation State Calculation
        prefix = ""
        if self.has_armor and self.has_gun: prefix = "armor_gun_"
        elif self.has_armor: prefix = "armor_"
        elif self.has_gun: prefix = "gun_"
        else: prefix = "normal_"
        
        if dx != 0:
            self.animation_timer += 1
            if self.animation_timer > 10: # Switch frame every 10 ticks
                self.animation_timer = 0
                self.current_frame = (self.current_frame + 1) % 2
            
            direction = 'right' if self.facing_right else 'left'
            self.image = assets.assets.player_sprites[f'{prefix}walk_{direction}'][self.current_frame]
        else:
            self.animation_timer = 0 # Reset timer on stop
            direction = 'right' if self.facing_right else 'left'
            self.image = assets.assets.player_sprites[f'{prefix}idle_{direction}'][0]

        # Jump
        if (keys[pygame.K_SPACE]) and self.on_ground:
            self.vel_y = PLAYER_JUMP + (ARMORED_JUMP_BONUS if self.has_armor else 0)
            self.on_ground = False
            
        # Gravity
        self.vel_y += GRAVITY
        dy = self.vel_y
        
        # Collision
        self.on_ground = False
        # X Axis
        self.rect.x += dx
        hits = pygame.sprite.spritecollide(self, platforms, False)
        for hit in hits:
            if dx > 0:
                self.rect.right = hit.rect.left
            elif dx < 0:
                self.rect.left = hit.rect.right
                
        # Y Axis
        self.rect.y += dy
        hits = pygame.sprite.spritecollide(self, platforms, False)
        for hit in hits:
            if dy > 0:
                self.rect.bottom = hit.rect.top
                self.vel_y = 0
                self.on_ground = True
            elif dy < 0:
                self.rect.top = hit.rect.bottom
                self.vel_y = 0
                
        # Screen boundaries
        if self.rect.left < 0: self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH: self.rect.right = SCREEN_WIDTH
        if self.rect.bottom > SCREEN_HEIGHT: 
            self.rect.bottom = SCREEN_HEIGHT
            self.vel_y = 0
            self.on_ground = True

    def shoot(self):
        if self.has_gun:
            direction = 1 if self.facing_right else -1
            return Bullet(self.rect.centerx, self.rect.centery, direction)
        return None

class AttackEffect(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        # Draw a claw scratch mark (3 lines)
        pygame.draw.line(self.image, WHITE, (5, 5), (35, 35), 3)
        pygame.draw.line(self.image, WHITE, (10, 0), (40, 30), 3)
        pygame.draw.line(self.image, WHITE, (0, 10), (30, 40), 3)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.timer = 10 # Frames to live
        
    def update(self):
        self.timer -= 1
        if self.timer <= 0:
            self.kill()

class Item(pygame.sprite.Sprite):
    def __init__(self, x, y, item_type):
        super().__init__()
        self.item_type = item_type # "armor" or "gun"
        self.image = assets.assets.create_item_surface(item_type)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.start_y = y
        self.timer = 0
        
    def update(self):
        # Bobbing animation
        self.timer += 0.1
        self.rect.y = self.start_y + math.sin(self.timer) * 5

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, direction):
        super().__init__()
        self.image = assets.assets.bullet
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.speed = BULLET_SPEED * direction
        
    def update(self):
        self.rect.x += self.speed
        if self.rect.right < 0 or self.rect.left > SCREEN_WIDTH:
            self.kill()

class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, direction):
        super().__init__()
        self.image = assets.assets.enemy_bullet
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.speed = BULLET_SPEED * 0.8 * direction # Slower than player bullet
        
    def update(self):
        self.rect.x += self.speed
        if self.rect.right < 0 or self.rect.left > SCREEN_WIDTH:
            self.kill()

class HitEffect(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        # Draw a white flash/star
        pygame.draw.circle(self.image, WHITE, (10, 10), 8)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.timer = 5 # Short flash
        
    def update(self):
        self.timer -= 1
        if self.timer <= 0:
            self.kill()

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, patrol_range=100):
        super().__init__()
        self.image = assets.assets.enemy_soldier
        self.rect = self.image.get_rect()
        self.rect.bottomleft = (x, y)
        self.start_x = x
        self.patrol_range = patrol_range
        self.speed = ENEMY_SPEED
        self.health = 30
        self.max_health = 30
        self.shoot_timer = 0
        self.direction = 1 # 1: right, -1: left
        
    def update(self, bullets_group=None):
        # Patrol
        self.rect.x += self.speed
        if self.speed > 0:
            self.direction = 1
            if self.rect.x > self.start_x + self.patrol_range:
                self.speed = -ENEMY_SPEED
                self.image = pygame.transform.flip(assets.assets.enemy_soldier, True, False)
        else:
            self.direction = -1
            if self.rect.x < self.start_x:
                self.speed = ENEMY_SPEED
                self.image = assets.assets.enemy_soldier
                
        # Shoot logic (Randomly shoot if bullets_group is provided)
        if bullets_group is not None:
            self.shoot_timer += 1
            if self.shoot_timer > 120: # Shoot every 2 seconds approx
                self.shoot_timer = 0
                bullet = EnemyBullet(self.rect.centerx, self.rect.centery, self.direction)
                bullets_group.add(bullet)
            
    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.kill()

class Boss(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = assets.assets.boss
        self.rect = self.image.get_rect()
        self.rect.bottomleft = (x, y)
        self.health = 500
        self.max_health = 500
        self.speed = 3
        self.direction = -1
        
        # Skill System
        self.state = "IDLE" # IDLE, SHOOT, PREPARE_DASH, DASHING, COOLDOWN
        self.state_timer = 0
        self.dash_target_x = 0
        
    def update(self, bullets_group=None, player=None):
        import random
        
        self.state_timer += 1
        
        if self.state == "IDLE":
            # Normal Movement
            self.rect.x += self.speed * self.direction
            if self.rect.left < 0:
                self.rect.left = 0
                self.direction *= -1
            elif self.rect.right > SCREEN_WIDTH:
                self.rect.right = SCREEN_WIDTH
                self.direction *= -1
            
            # Update visual direction (Tank always faces left or right)
            if self.direction == 1:
                self.image = pygame.transform.flip(assets.assets.boss, True, False)
            else:
                self.image = assets.assets.boss

            # Randomly choose next action
            if self.state_timer > 60: # Decide every second
                self.state_timer = 0
                choice = random.random()
                if choice < 0.02: # 2% chance to dash
                    self.state = "PREPARE_DASH"
                    self.state_timer = 0
                elif choice < 0.05 and bullets_group: # 3% chance to shoot
                    self.state = "SHOOT"
                    self.state_timer = 0
                    
        elif self.state == "SHOOT":
            if self.state_timer == 30: # Delay shot
                # Shoot towards player or just forward
                shoot_dir = self.direction
                if player:
                    shoot_dir = 1 if player.rect.centerx > self.rect.centerx else -1
                
                if bullets_group:
                    bullet = EnemyBullet(self.rect.centerx, self.rect.centery, shoot_dir)
                    # Boss bullet is bigger/faster? For now same
                    bullet.speed = 8 * shoot_dir
                    bullets_group.add(bullet)
                
                self.state = "IDLE"
                self.state_timer = 0
                
        elif self.state == "PREPARE_DASH":
            # Visual cue: Shake effect
            shake_offset = (self.state_timer % 4) - 2
            self.rect.x += shake_offset
            
            # Preparation time: 1.5 seconds (90 ticks)
            if self.state_timer > 90:
                self.state = "DASHING"
                self.state_timer = 0
                # Dash towards player
                if player:
                    self.direction = 1 if player.rect.centerx > self.rect.centerx else -1
                self.dash_speed = 15 * self.direction
                
        elif self.state == "DASHING":
            self.rect.x += self.dash_speed
            
            # Stop if hit wall or timer ends
            if self.rect.left < 0:
                self.rect.left = 0
                self.state = "COOLDOWN"
                self.state_timer = 0
            elif self.rect.right > SCREEN_WIDTH:
                self.rect.right = SCREEN_WIDTH
                self.state = "COOLDOWN"
                self.state_timer = 0
            elif self.state_timer > 30:
                self.state = "COOLDOWN"
                self.state_timer = 0
                
        elif self.state == "COOLDOWN":
            if self.state_timer > 180: # 3 seconds cooldown
                self.state = "IDLE"
                self.state_timer = 0
            
    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.kill()

class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, w, h):
        super().__init__()
        self.image = pygame.Surface((w, h))
        self.image.fill(ICE_BLUE)
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
