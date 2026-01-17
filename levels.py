import pygame
from settings import *
from sprites import Player, Enemy, Boss, Platform, Bullet, Item
import assets

class LevelManager:
    def __init__(self, screen):
        self.screen = screen
        assets.load_assets()
        self.current_level = 1
        self.state = "MENU" # MENU, PLAYING, GAMEOVER, VICTORY, LEVEL_TRANSITION, CUTSCENE
        self.transition_timer = 0
        self.setup_level()
        self.popup_texts = [] # List of (text, x, y, timer)
        self.attack_effects = pygame.sprite.Group() # List of temporary effects
        
        # Dialogue System
        self.dialogue_queue = []
        self.current_dialogue = None
        self.dialogue_text_display = ""
        self.dialogue_char_index = 0
        self.dialogue_timer = 0
        
    def setup_level(self):
        self.all_sprites = pygame.sprite.Group()
        self.platforms = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.items = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        
        # Ground
        ground = Platform(0, SCREEN_HEIGHT - 40, SCREEN_WIDTH, 40)
        self.all_sprites.add(ground)
        self.platforms.add(ground)
        
        # Preserve player state if moving levels, else create new
        if hasattr(self, 'player') and self.state != "GAMEOVER" and self.state != "VICTORY" and self.state != "MENU":
            # Keep upgrades/health
            # Reset position
            self.player.rect.topleft = (20, SCREEN_HEIGHT - 100)
            self.player.vel_y = 0
        else:
            self.player = Player(20, SCREEN_HEIGHT - 100)
            
        self.all_sprites.add(self.player)
        
        if self.current_level == 1:
            # Tutorial Level
            p1 = Platform(300, 450, 200, 20)
            self.all_sprites.add(p1)
            self.platforms.add(p1)
            
            e1 = Enemy(500, SCREEN_HEIGHT - 40, 200)
            self.all_sprites.add(e1)
            self.enemies.add(e1)
            
        elif self.current_level == 2:
            # Random items
            import random
            # Spawn Armor
            item1 = Item(random.randint(200, 600), SCREEN_HEIGHT - 100, "armor")
            self.all_sprites.add(item1)
            self.items.add(item1)
            
            # Spawn Gun
            item2 = Item(random.randint(200, 600), 300, "gun")
            self.all_sprites.add(item2)
            self.items.add(item2)
            
            p1 = Platform(200, 450, 150, 20)
            p2 = Platform(500, 350, 150, 20)
            self.all_sprites.add(p1, p2)
            self.platforms.add(p1, p2)
            
            for i in range(3):
                e = Enemy(300 + i*150, SCREEN_HEIGHT - 40, 100)
                self.all_sprites.add(e)
                self.enemies.add(e)
                
        elif self.current_level == 3:
            # Boss Level
            
            # Spawn Random Health Packs
            import random
            for _ in range(2):
                x = random.randint(100, SCREEN_WIDTH - 100)
                item = Item(x, SCREEN_HEIGHT - 100, "health")
                self.all_sprites.add(item)
                self.items.add(item)
                
            self.boss = Boss(600, SCREEN_HEIGHT - 40)
            # Increase boss damage or health if needed
            self.boss.max_health = 800
            self.boss.health = 800
            self.all_sprites.add(self.boss)
            self.enemies.add(self.boss)

    def start_cutscene(self):
        self.state = "CUTSCENE"
        self.dialogue_queue = [
            {"char": "soldier", "name": "士兵", "text": "川普总统命令我们来获取石油，赶快交出石油，否则我们将占领格陵兰岛！"},
            {"char": "bear", "name": "北极熊", "text": "格陵兰岛是我们的家园，我们誓死捍卫！"}
        ]
        self.next_dialogue()

    def next_dialogue(self):
        if self.dialogue_queue:
            self.current_dialogue = self.dialogue_queue.pop(0)
            self.dialogue_text_display = ""
            self.dialogue_char_index = 0
            self.dialogue_timer = 0
        else:
            self.state = "PLAYING"
            self.current_dialogue = None

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.state == "MENU":
                if event.key == pygame.K_RETURN:
                    self.start_cutscene() # Start cutscene instead of playing directly
                if event.key == pygame.K_q:
                    pygame.quit()
                    import sys
                    sys.exit()
            elif self.state == "CUTSCENE":
                if event.key == pygame.K_SPACE:
                    # If text not fully displayed, skip to end
                    if len(self.dialogue_text_display) < len(self.current_dialogue['text']):
                        self.dialogue_text_display = self.current_dialogue['text']
                        self.dialogue_char_index = len(self.dialogue_text_display)
                    else:
                        self.next_dialogue()
            elif self.state == "LEVEL_TRANSITION":
                # Press any key to continue
                self.current_level += 1
                self.state = "PLAYING"
                self.setup_level()
            elif self.state == "PLAYING":
                if event.key == pygame.K_k: # Shoot (K key)
                    # Remote Attack / Shoot
                    if self.player.has_gun:
                        bullet = self.player.shoot()
                        if bullet:
                            self.all_sprites.add(bullet)
                            self.player_bullets.add(bullet)
                    else:
                         self.show_popup_text("需要武器装备！", self.player.rect.centerx, self.player.rect.top - 50)
                         
                if event.key == pygame.K_j: # Melee (J key)
                    # Melee attack logic (simple hitbox check in front)
                    hit_rect = pygame.Rect(self.player.rect.right if self.player.facing_right else self.player.rect.left - 40, 
                                         self.player.rect.y, 40, self.player.rect.height)
                    
                    # Create Visual Effect
                    from sprites import AttackEffect
                    effect = AttackEffect(hit_rect.centerx, hit_rect.centery)
                    self.attack_effects.add(effect)
                    
                    hits = [e for e in self.enemies if hit_rect.colliderect(e.rect)]
                    for e in hits:
                        e.take_damage(20)
                        
                        # Visual Feedback: Hit Effect
                        from sprites import HitEffect
                        effect = HitEffect(e.rect.centerx, e.rect.centery)
                        self.attack_effects.add(effect)
                        
            elif self.state == "LEVEL_TRANSITION":
                # Press any key to continue
                self.current_level += 1
                self.state = "PLAYING"
                self.setup_level()
            elif self.state in ["GAMEOVER", "VICTORY"]:
                if event.key == pygame.K_r:
                    self.current_level = 1
                    self.state = "MENU"
                    self.setup_level()

    def show_popup_text(self, text, x, y):
        self.popup_texts.append({'text': text, 'x': x, 'y': y, 'timer': 60}) # 1 second duration

    def update(self):
        if self.state == "CUTSCENE":
            # Typewriter effect
            if self.current_dialogue:
                self.dialogue_timer += 1
                if self.dialogue_timer > 3: # Speed of typing
                    self.dialogue_timer = 0
                    if self.dialogue_char_index < len(self.current_dialogue['text']):
                        self.dialogue_char_index += 1
                        self.dialogue_text_display = self.current_dialogue['text'][:self.dialogue_char_index]
        
        elif self.state == "PLAYING":
            # Update popups
            for popup in self.popup_texts[:]:
                popup['timer'] -= 1
                popup['y'] -= 1 # Float up
                if popup['timer'] <= 0:
                    self.popup_texts.remove(popup)

            keys = pygame.key.get_pressed()
            self.player.update(keys, self.platforms)
            self.bullets.update()
            self.player_bullets.update()
            self.enemy_bullets.update()
            self.attack_effects.update()
            
            # Update enemies with bullets group for shooting
            for enemy in self.enemies:
                if isinstance(enemy, Boss):
                    enemy.update(self.enemy_bullets, self.player)
                else:
                    enemy.update(self.enemy_bullets)
            
            # Bullet collisions
            # Player bullets hit enemies
            hits = pygame.sprite.groupcollide(self.enemies, self.player_bullets, False, True)
            for enemy, bullets in hits.items():
                enemy.take_damage(10) # Lower damage for ranged
                
                # Visual Feedback: Hit Effect
                from sprites import HitEffect
                effect = HitEffect(enemy.rect.centerx, enemy.rect.centery)
                self.attack_effects.add(effect)
                
            # Enemy bullets hit player
            hits = pygame.sprite.spritecollide(self.player, self.enemy_bullets, True)
            if hits:
                self.player.take_damage(10)
                if self.player.health <= 0:
                    self.state = "GAMEOVER"

            # Boss Body Collision (Ramming)
            if self.current_level == 3 and hasattr(self, 'boss') and self.boss.alive():
                if pygame.sprite.collide_rect(self.player, self.boss):
                    # Higher damage if boss is dashing
                    damage = 30 if self.boss.state == "DASHING" else 1 # Reduced from 50
                    self.player.take_damage(damage)
                    # Knockback
                    if self.player.rect.centerx < self.boss.rect.centerx:
                        self.player.rect.x -= 50
                    else:
                        self.player.rect.x += 50
                    
                    if self.player.health <= 0:
                        self.state = "GAMEOVER"
                
            # Item collisions
            hits = pygame.sprite.spritecollide(self.player, self.items, True)
            for item in hits:
                if item.item_type == "armor":
                    self.player.equip_armor()
                    self.show_popup_text("护甲装备！", self.player.rect.centerx, self.player.rect.top - 50)
                elif item.item_type == "gun":
                    self.player.equip_gun()
                    self.show_popup_text("武器装备！", self.player.rect.centerx, self.player.rect.top - 50)
                elif item.item_type == "health":
                    self.player.health = min(self.player.health + 50, self.player.max_health)
                    self.show_popup_text("生命恢复！", self.player.rect.centerx, self.player.rect.top - 50)
                
            # Check Level Completion
            if len(self.enemies) == 0:
                if self.current_level < 3:
                    self.state = "LEVEL_TRANSITION"
                    self.transition_timer = pygame.time.get_ticks()
                else:
                    self.state = "VICTORY"
                    
            # Check Player Death
            # (Already handled by bullet/boss collision, but keep generic enemy collision)
            hits = pygame.sprite.spritecollide(self.player, self.enemies, False)
            for hit in hits:
                if not isinstance(hit, Boss): # Boss handled separately
                    self.player.take_damage(1)
                    if self.player.health <= 0:
                        self.state = "GAMEOVER"

    def draw(self):
        if self.state == "MENU":
            # Background
            self.screen.blit(assets.assets.menu_background, (0, 0))
            
            # Title with Box Background
            title_text = "守卫格陵兰"
            title_surf = assets.assets.font_title.render(title_text, True, DARK_BLUE)
            title_rect = title_surf.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 120))
            
            # Draw semi-transparent background box for title
            bg_rect = title_rect.inflate(40, 20)
            
            # Create a transparent surface
            box_surf = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(box_surf, (255, 255, 255, 128), box_surf.get_rect(), border_radius=10) # 50% opacity
            pygame.draw.rect(box_surf, DARK_BLUE, box_surf.get_rect(), 4, border_radius=10) # Border
            
            self.screen.blit(box_surf, bg_rect.topleft)
            
            self.screen.blit(title_surf, title_rect)
            
            # Buttons (No mouse interaction, just visual)
            # Start Text
            start_rect = pygame.Rect(SCREEN_WIDTH//2 - 120, SCREEN_HEIGHT//2 + 20, 240, 50)
            pygame.draw.rect(self.screen, BLACK, start_rect, border_radius=5)
            pygame.draw.rect(self.screen, GOLD, start_rect, 2, border_radius=5)
            
            start_surf = assets.assets.font_text.render("开始游戏 (Enter 键)", True, WHITE)
            start_text_rect = start_surf.get_rect(center=start_rect.center)
            self.screen.blit(start_surf, start_text_rect)

            # Quit Text
            quit_rect = pygame.Rect(SCREEN_WIDTH//2 - 120, SCREEN_HEIGHT//2 + 90, 240, 50)
            pygame.draw.rect(self.screen, BLACK, quit_rect, border_radius=5)
            pygame.draw.rect(self.screen, RED, quit_rect, 2, border_radius=5)
            
            quit_surf = assets.assets.font_text.render("退出游戏 (Q 键)", True, WHITE)
            quit_text_rect = quit_surf.get_rect(center=quit_rect.center)
            self.screen.blit(quit_surf, quit_text_rect)
            
            # Instructions (Smaller at bottom, in blank space) - REMOVED
            # instr_text = "操作说明: WASD/方向键移动 | K/空格跳跃 | J/Z攻击"
            # instr_surf = assets.assets.font_small.render(instr_text, True, BLACK)
            # instr_rect = instr_surf.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT - 30))
            
            # Optional: Draw a light background for text readability if needed
            # bg_rect = instr_rect.inflate(20, 10)
            # pygame.draw.rect(self.screen, (255, 255, 255, 200), bg_rect, border_radius=5)
            
            # self.screen.blit(instr_surf, instr_rect)
            
        elif self.state == "LEVEL_TRANSITION":
            self.screen.fill(BLACK)
            self.draw_text_centered(f"Level {self.current_level} Completed!", -50, 48, WHITE)
            self.draw_text_centered("Press Any Key for Next Level", 50, 24, GOLD)
            
        elif self.state == "PLAYING" or self.state == "CUTSCENE":
            # Draw Background based on level
            bg = assets.assets.level_backgrounds.get(self.current_level)
            if bg:
                self.screen.blit(bg, (0, 0))
            else:
                self.screen.fill(ICE_BLUE)
                
            self.all_sprites.draw(self.screen)
            self.enemy_bullets.draw(self.screen) # Draw enemy bullets
            
            # Draw Item Highlights
            for item in self.items:
                # 1. Glow Circle
                import math
                glow_radius = 25 + math.sin(pygame.time.get_ticks() * 0.005) * 5
                glow_surf = pygame.Surface((glow_radius*2, glow_radius*2), pygame.SRCALPHA)
                pygame.draw.circle(glow_surf, (255, 215, 0, 100), (glow_radius, glow_radius), glow_radius)
                self.screen.blit(glow_surf, (item.rect.centerx - glow_radius, item.rect.centery - glow_radius))
                
                # 2. Item Name
                if item.item_type == "armor": text = "护甲"
                elif item.item_type == "gun": text = "武器"
                else: text = "血包"
                
                self.draw_text_shadow(text, item.rect.centerx - 20, item.rect.top - 30, color=GOLD)
            
            # Draw Attack Effects
            self.attack_effects.draw(self.screen)
            
            # Draw Popups
            for popup in self.popup_texts:
                self.draw_text_shadow(popup['text'], popup['x'], popup['y'], color=GOLD)

            # UI
            self.draw_health_bars()
            # Move Level indicator to Top-Right
            self.draw_text_shadow(f"Level: {self.current_level}", SCREEN_WIDTH - 120, 10, color=WHITE)
            
            # Draw Controls Hint (Top-Left)
            self.draw_controls_hint()
            
            if self.current_level == 1:
                # self.draw_text_centered("Tutorial: Use Arrows to Move, J to Attack", -200) # Removed in favor of global hint
                pass
            elif self.current_level == 2:
                # self.draw_text_centered("ARMORED MODE: Press J to Shoot!", -200) # Removed
                pass
            
            # Draw Dialogue Box if in CUTSCENE
            if self.state == "CUTSCENE" and self.current_dialogue:
                self.draw_dialogue_box()
                
        elif self.state == "GAMEOVER":
            self.draw_text_centered("GAME OVER", -50, 48, RED)
            self.draw_text_centered("Press R to Restart", 50, 24, WHITE)
            
        elif self.state == "VICTORY":
            self.draw_text_centered("VICTORY!", -50, 48, GOLD)
            self.draw_text_centered("Greenland is Safe!", 0, 24, WHITE)
            self.draw_text_centered("Press R to Restart", 50, 24, WHITE)

    def draw_dialogue_box(self):
        # Box Settings
        box_height = 150
        box_y = SCREEN_HEIGHT - box_height
        padding = 20
        portrait_size = 100
        
        # 1. Background Box (Wood/Paper style)
        pygame.draw.rect(self.screen, (255, 248, 220), (0, box_y, SCREEN_WIDTH, box_height)) # Cream background
        pygame.draw.rect(self.screen, (139, 69, 19), (0, box_y, SCREEN_WIDTH, 5)) # Top Border (Brown)
        
        # 2. Portrait
        if self.current_dialogue['char'] == 'trump':
            portrait = assets.assets.trump_portrait
        elif self.current_dialogue['char'] == 'soldier':
            portrait = assets.assets.soldier_portrait
        else:
            portrait = assets.assets.bear_portrait
            
        self.screen.blit(portrait, (padding, box_y + (box_height - portrait_size)//2))
        
        # 3. Name Tag
        name_font = assets.assets.font_text
        name_surf = name_font.render(self.current_dialogue['name'], True, (139, 69, 19)) # Brown text
        self.screen.blit(name_surf, (padding + portrait_size + padding, box_y + 20))
        
        # 4. Dialogue Text (Typewriter & Wrap)
        text_font = assets.assets.font_text
        start_x = padding + portrait_size + padding
        start_y = box_y + 60
        max_width = SCREEN_WIDTH - start_x - padding
        
        # Helper function to wrap text
        def wrap_text(text, font, max_width):
            lines = []
            current_line = ""
            for char in text:
                if font.size(current_line + char)[0] < max_width:
                    current_line += char
                else:
                    lines.append(current_line)
                    current_line = char
            lines.append(current_line)
            return lines

        # Draw wrapped text
        current_text = self.dialogue_text_display
        lines = wrap_text(current_text, text_font, max_width)
        
        line_height = 30
        for i, line in enumerate(lines):
            text_surf = text_font.render(line, True, BLACK)
            self.screen.blit(text_surf, (start_x, start_y + i * line_height))
        
        # 5. Continue Indicator (Blinking arrow)
        if len(self.dialogue_text_display) == len(self.current_dialogue['text']):
             if (pygame.time.get_ticks() // 500) % 2 == 0:
                 arrow_surf = text_font.render("▼ (按空格继续)", True, (100, 100, 100))
                 self.screen.blit(arrow_surf, (SCREEN_WIDTH - 180, SCREEN_HEIGHT - 40))

    def draw_controls_hint(self):
        # Instructions
        controls = [
            "移动: A/D 或 ←/→",
            "跳跃: 空格键",
            "近战: J 键",
            "射击: K 键 (需武器)",
            "退出: Q 键"
        ]
        
        # Settings
        font = assets.assets.font_small
        line_height = 24
        padding = 10
        x = 10
        y = 10
        
        # Calculate box size
        max_width = 0
        total_height = len(controls) * line_height
        
        for line in controls:
            w = font.size(line)[0]
            if w > max_width:
                max_width = w
                
        # Draw box
        bg_rect = pygame.Rect(x, y, max_width + padding * 2, total_height + padding * 2)
        
        # Semi-transparent background
        box_surf = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(box_surf, (0, 0, 0, 128), box_surf.get_rect(), border_radius=5) # Black with alpha
        pygame.draw.rect(box_surf, WHITE, box_surf.get_rect(), 1, border_radius=5) # White border
        self.screen.blit(box_surf, bg_rect.topleft)
        
        # Draw text
        for i, line in enumerate(controls):
            surf = font.render(line, True, WHITE)
            self.screen.blit(surf, (x + padding, y + padding + i * line_height))

    def draw_health_bars(self):
        # 1. Player Health (Bottom Left, Green)
        bar_width = 200
        bar_height = 20
        fill = (self.player.health / self.player.max_health) * bar_width
        outline_rect = pygame.Rect(10, SCREEN_HEIGHT - 30, bar_width, bar_height)
        fill_rect = pygame.Rect(10, SCREEN_HEIGHT - 30, fill, bar_height)
        
        # Background for health bar
        pygame.draw.rect(self.screen, DARK_GRAY, outline_rect)
        # Health fill
        pygame.draw.rect(self.screen, GREEN, fill_rect)
        # Border
        pygame.draw.rect(self.screen, WHITE, outline_rect, 2)
        
        self.draw_text_shadow("HP", 10, SCREEN_HEIGHT - 55, color=GREEN)

        # 1.5 Player Armor (Right of Health, Blue)
        if self.player.has_armor and self.player.armor_value > 0:
            bar_width = 200
            bar_height = 20
            # Position: Right of Health Bar (10 + 200 + 20 padding = 230)
            x_pos = 230
            y_pos = SCREEN_HEIGHT - 30
            
            fill = (self.player.armor_value / self.player.max_armor_value) * bar_width
            outline_rect = pygame.Rect(x_pos, y_pos, bar_width, bar_height)
            fill_rect = pygame.Rect(x_pos, y_pos, fill, bar_height)
            
            # Background
            pygame.draw.rect(self.screen, DARK_GRAY, outline_rect)
            # Fill
            pygame.draw.rect(self.screen, CYAN, fill_rect) # Blue for armor
            # Border
            pygame.draw.rect(self.screen, WHITE, outline_rect, 2)
            
            self.draw_text_shadow("MP", x_pos, SCREEN_HEIGHT - 55, color=CYAN)

        # 2. Enemy Health (Overhead, Red)
        for enemy in self.enemies:
            if isinstance(enemy, Boss):
                continue
                
            width = enemy.rect.width
            height = 5
            fill = (enemy.health / enemy.max_health) * width
            
            # Background
            bg_rect = pygame.Rect(enemy.rect.left, enemy.rect.top - 10, width, height)
            pygame.draw.rect(self.screen, BLACK, bg_rect)
            
            fill_rect = pygame.Rect(enemy.rect.left, enemy.rect.top - 10, fill, height)
            pygame.draw.rect(self.screen, RED, fill_rect)

        # 3. Boss Health (Top, Full Width, Red)
        if self.current_level == 3 and hasattr(self, 'boss') and self.boss.alive():
            bar_width = SCREEN_WIDTH - 40 # Padding
            bar_height = 30
            fill = (self.boss.health / self.boss.max_health) * bar_width
            
            x_pos = 20
            y_pos = 10
            
            # Background
            outline_rect = pygame.Rect(x_pos, y_pos, bar_width, bar_height)
            pygame.draw.rect(self.screen, DARK_GRAY, outline_rect)
            
            # Fill
            fill_rect = pygame.Rect(x_pos, y_pos, fill, bar_height)
            pygame.draw.rect(self.screen, RED, fill_rect)
            
            # Border
            pygame.draw.rect(self.screen, WHITE, outline_rect, 3)
            
            # Text centered with shadow
            text = "BOSS 血条"
            self.draw_text_shadow_centered(text, y_pos + bar_height//2 - 12, color=WHITE)

    def draw_text(self, text, x, y, color=BLACK):
        surf = assets.assets.font_text.render(text, True, color)
        self.screen.blit(surf, (x, y))

    def draw_text_shadow(self, text, x, y, color=WHITE, shadow_color=BLACK):
        surf_shadow = assets.assets.font_text.render(text, True, shadow_color)
        surf = assets.assets.font_text.render(text, True, color)
        self.screen.blit(surf_shadow, (x+2, y+2))
        self.screen.blit(surf, (x, y))
        
    def draw_text_shadow_centered(self, text, y, color=WHITE, shadow_color=BLACK):
        surf_shadow = assets.assets.font_text.render(text, True, shadow_color)
        surf = assets.assets.font_text.render(text, True, color)
        
        rect_shadow = surf_shadow.get_rect(center=(SCREEN_WIDTH//2 + 2, y + 2))
        rect = surf.get_rect(center=(SCREEN_WIDTH//2, y))
        
        self.screen.blit(surf_shadow, rect_shadow)
        self.screen.blit(surf, rect)

    def draw_text_centered(self, text, y_offset, size=24, color=BLACK):
        if size == 48:
             font = assets.assets.font_subtitle
        elif size == 96:
             font = assets.assets.font_title 
        else:
             font = assets.assets.font_text if size == 24 else assets.assets.font_small
             
        surf = font.render(text, True, color)
        rect = surf.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + y_offset))
        self.screen.blit(surf, rect)
