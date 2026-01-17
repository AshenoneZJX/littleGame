import pygame
import os
import sys
from settings import *

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

class Assets:
    def __init__(self):
        self.font_title = self.get_chinese_font(96) # Larger title font
        self.font_subtitle = self.get_chinese_font(48) # Subtitle font
        self.font_text = self.get_chinese_font(24)
        self.font_small = self.get_chinese_font(18)
        
        self.menu_background = self.create_menu_background()
        self.level_backgrounds = self.create_level_backgrounds()
        
        self.player_sprites = self.create_polar_bear_sprites()
        self.player_idle = self.player_sprites['normal_idle_right'][0] # Default for compatibility
        self.player_armored = self.player_sprites['armor_idle_right'][0]
        
        self.enemy_soldier = self.create_soldier_surface()
        self.boss = self.create_tank_boss_surface()
        
        self.bullet = self.create_circle_surface(8, ICE_BLUE)
        self.enemy_bullet = self.create_circle_surface(6, RED)
        
        self.trump_portrait = self.create_portrait("trump")
        self.soldier_portrait = self.create_portrait("soldier")
        self.bear_portrait = self.create_portrait("bear")
        
        self.ground_tile = self.create_blocky_surface(40, 40, SNOW_WHITE)
        self.platform_tile = self.create_blocky_surface(40, 20, ICE_BLUE)

    def get_chinese_font(self, size):
        # List of common Chinese fonts on Windows and macOS
        # Prioritize 'heiti' and 'simhei' for bold sans-serif look
        possible_fonts = ['heiti', 'simhei', 'stheitilight', 'pingfang', 'songti', 'microsoftyahei', 'stsong']
        available_fonts = pygame.font.get_fonts()
        for f in possible_fonts:
            if f in available_fonts:
                font = pygame.font.SysFont(f, size)
                font.set_bold(True)
                return font
        font = pygame.font.SysFont("Arial", size)
        font.set_bold(True)
        return font

    def create_menu_background(self):
        try:
            image_path = resource_path("assets/image/生成像素游戏素材图.png")
            bg = pygame.image.load(image_path)
            bg = pygame.transform.scale(bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
            return bg
        except Exception as e:
            print(f"Failed to load background image: {e}")
            # Fallback to procedural generation
            surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            # Sky gradient
            for y in range(SCREEN_HEIGHT):
                color = (0, 0, max(0, 50 - y // 10)) # Dark night sky
                pygame.draw.line(surf, color, (0, y), (SCREEN_WIDTH, y))
                
            # Aurora Borealis (Greenish waves)
            for i in range(5):
                points = []
                for x in range(0, SCREEN_WIDTH + 20, 20):
                    y = 100 + i * 30 + 20 * pygame.math.Vector2(x/100, i).length() % 50 # Simple wave simulation
                    points.append((x, y))
                points.append((SCREEN_WIDTH, SCREEN_HEIGHT))
                points.append((0, SCREEN_HEIGHT))
                
                aurora_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                color = (0, 255, 100, 30) # Transparent green
                pygame.draw.polygon(aurora_surf, color, points)
                surf.blit(aurora_surf, (0,0))

            # Snowy Mountains
            pygame.draw.polygon(surf, (200, 200, 255), [(0, SCREEN_HEIGHT), (200, 300), (400, SCREEN_HEIGHT)])
            pygame.draw.polygon(surf, (220, 220, 255), [(300, SCREEN_HEIGHT), (500, 250), (700, SCREEN_HEIGHT)])
            pygame.draw.polygon(surf, (240, 240, 255), [(600, SCREEN_HEIGHT), (750, 350), (SCREEN_WIDTH, SCREEN_HEIGHT)])
            
            # Ground
            pygame.draw.rect(surf, SNOW_WHITE, (0, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50))
            
            return surf

    def create_level_backgrounds(self):
        backgrounds = {}
        
        # Level 1: Open Snowfield (Bright Day)
        surf1 = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        # Sky
        pygame.draw.rect(surf1, (135, 206, 235), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)) # Sky Blue
        # Distant Mountains
        pygame.draw.polygon(surf1, (220, 240, 255), [(0, 500), (150, 200), (300, 500)])
        pygame.draw.polygon(surf1, (230, 245, 255), [(200, 500), (400, 250), (600, 500)])
        pygame.draw.polygon(surf1, (240, 250, 255), [(500, 500), (700, 300), (800, 500)])
        # Ground
        pygame.draw.rect(surf1, SNOW_WHITE, (0, SCREEN_HEIGHT - 60, SCREEN_WIDTH, 60))
        backgrounds[1] = surf1
        
        # Level 2: Ice Cave / Glacier (Darker, Blue tint)
        surf2 = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        # Sky/Cave wall
        pygame.draw.rect(surf2, (20, 30, 60), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)) # Dark Blue
        # Icicles
        for i in range(0, SCREEN_WIDTH, 40):
            height = 20 + (i * 12345 % 50)
            pygame.draw.polygon(surf2, (100, 200, 255), [(i, 0), (i+20, height), (i+40, 0)])
        # Ground
        pygame.draw.rect(surf2, (200, 220, 255), (0, SCREEN_HEIGHT - 60, SCREEN_WIDTH, 60))
        backgrounds[2] = surf2
        
        # Level 3: Boss Arena (Sunset/Aurora, ominous)
        surf3 = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        # Sunset Sky
        for y in range(SCREEN_HEIGHT):
            color = (max(0, 100 - y//5), max(0, 50 - y//10), max(50, 100 - y//10))
            pygame.draw.line(surf3, color, (0, y), (SCREEN_WIDTH, y))
        # Aurora
        aurora_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.polygon(aurora_surf, (0, 255, 100, 50), [(0, 100), (200, 50), (400, 150), (600, 50), (800, 100), (800, 200), (0, 200)])
        surf3.blit(aurora_surf, (0, 0))
        # Ground
        pygame.draw.rect(surf3, (200, 200, 210), (0, SCREEN_HEIGHT - 60, SCREEN_WIDTH, 60))
        backgrounds[3] = surf3
        
        return backgrounds

    def create_polar_bear_sprites(self):
        # Returns a nested dict for different states
        
        # Canvas size: 64x64 for more detail
        def draw_bear(leg_offset_1, leg_offset_2, has_armor=False, has_gun=False):
            surf = pygame.Surface((64, 64), pygame.SRCALPHA)
            
            # Colors
            BEAR_WHITE = (245, 245, 255)
            BEAR_SHADOW = (220, 220, 240)
            ARMOR_LIGHT = (180, 190, 200)
            ARMOR_DARK = (100, 110, 120)
            GUN_METAL = (50, 50, 60)
            
            # --- Base Bear (Side View) ---
            
            # Legs (Back)
            # Thigh
            pygame.draw.rect(surf, BEAR_SHADOW, (20 + leg_offset_1, 40, 10, 12))
            # Calf/Foot
            pygame.draw.rect(surf, BEAR_SHADOW, (22 + leg_offset_1, 52, 8, 10))
            
            # Body (Main)
            # Torso - rounded rect
            pygame.draw.rect(surf, BEAR_WHITE, (15, 20, 30, 25))
            pygame.draw.rect(surf, BEAR_WHITE, (18, 18, 24, 30)) # Vertical bulk
            
            # Arms (Back arm hidden or just visible)
            # Let's assume arm is on side, static for now or swinging? 
            # For simplicity, arms hang down
            pygame.draw.rect(surf, BEAR_WHITE, (25, 28, 8, 15))
            
            # Head
            # Neck/Head connection
            pygame.draw.rect(surf, BEAR_WHITE, (30, 10, 15, 15))
            # Snout
            pygame.draw.rect(surf, BEAR_WHITE, (40, 15, 12, 8))
            # Nose
            pygame.draw.rect(surf, BLACK, (50, 15, 4, 4))
            # Eye
            pygame.draw.rect(surf, BLACK, (42, 12, 3, 3))
            # Ear
            pygame.draw.rect(surf, BEAR_WHITE, (32, 6, 6, 6))
            pygame.draw.rect(surf, (220, 200, 200), (34, 8, 2, 2)) # Inner ear
            
            # Legs (Front)
            # Thigh
            pygame.draw.rect(surf, BEAR_WHITE, (32 + leg_offset_2, 40, 10, 12))
            # Calf/Foot
            pygame.draw.rect(surf, BEAR_WHITE, (34 + leg_offset_2, 52, 8, 10))
            
            # --- Armor ---
            if has_armor:
                # Helmet
                # Top plate
                pygame.draw.rect(surf, ARMOR_LIGHT, (30, 6, 16, 6))
                # Face guard
                pygame.draw.rect(surf, ARMOR_DARK, (30, 12, 4, 12)) # Back of head
                pygame.draw.rect(surf, ARMOR_DARK, (38, 6, 2, 8)) # Top strap
                
                # Chest Plate
                pygame.draw.rect(surf, ARMOR_LIGHT, (16, 20, 28, 18))
                pygame.draw.rect(surf, ARMOR_DARK, (20, 24, 20, 10)) # Detail
                
                # Shoulder pad (visible side)
                pygame.draw.rect(surf, ARMOR_LIGHT, (24, 20, 12, 8))
                
            # --- Guns ---
            if has_gun:
                # Shoulder Cannon (Mounted on back/shoulder)
                # Base
                pygame.draw.rect(surf, GUN_METAL, (10, 15, 10, 10))
                # Barrels (Two tubes)
                pygame.draw.rect(surf, (30, 30, 30), (12, 10, 20, 6)) # Top barrel
                pygame.draw.rect(surf, (80, 80, 80), (32, 10, 4, 6)) # Muzzle
                
                pygame.draw.rect(surf, (30, 30, 30), (12, 18, 18, 6)) # Bottom barrel (slightly offset)
                pygame.draw.rect(surf, (80, 80, 80), (30, 18, 4, 6)) # Muzzle

            return surf

        states = {}
        
        # Combinations: Normal, Armor, Gun, Armor+Gun
        for armor in [False, True]:
            for gun in [False, True]:
                key_prefix = ""
                if armor and gun: key_prefix = "armor_gun_"
                elif armor: key_prefix = "armor_"
                elif gun: key_prefix = "gun_"
                else: key_prefix = "normal_"
                
                # Generate frames
                # Idle
                idle_r = draw_bear(0, 0, armor, gun)
                idle_l = pygame.transform.flip(idle_r, True, False)
                
                # Walk 1
                walk1_r = draw_bear(-4, 4, armor, gun)
                walk1_l = pygame.transform.flip(walk1_r, True, False)
                
                # Walk 2
                walk2_r = draw_bear(4, -4, armor, gun)
                walk2_l = pygame.transform.flip(walk2_r, True, False)
                
                states[f'{key_prefix}idle_right'] = [idle_r]
                states[f'{key_prefix}idle_left'] = [idle_l]
                states[f'{key_prefix}walk_right'] = [walk1_r, walk2_r]
                states[f'{key_prefix}walk_left'] = [walk1_l, walk2_l]

        return states

    def create_player_surface(self):
        # Built-in procedural pixel art bear (White with ears, eyes, nose)
        surf = pygame.Surface((40, 60), pygame.SRCALPHA)
        # Body
        pygame.draw.rect(surf, WHITE, (5, 20, 30, 35))
        # Legs
        pygame.draw.rect(surf, WHITE, (5, 55, 10, 5))
        pygame.draw.rect(surf, WHITE, (25, 55, 10, 5))
        # Head
        pygame.draw.rect(surf, WHITE, (5, 0, 30, 25))
        # Ears
        pygame.draw.rect(surf, WHITE, (5, 0, 8, 8))
        pygame.draw.rect(surf, WHITE, (27, 0, 8, 8))
        # Inner Ears
        pygame.draw.rect(surf, (255, 200, 200), (7, 2, 4, 4))
        pygame.draw.rect(surf, (255, 200, 200), (29, 2, 4, 4))
        # Eyes
        pygame.draw.rect(surf, BLACK, (10, 10, 4, 4))
        pygame.draw.rect(surf, BLACK, (26, 10, 4, 4))
        # Nose
        pygame.draw.rect(surf, BLACK, (17, 18, 6, 4))
        
        return surf

    def create_armored_player_surface(self):
        # Start with the base bear
        surf = self.create_player_surface()
        
        # Add Steel Armor (Grey pixels)
        # Helmet
        pygame.draw.rect(surf, GRAY, (4, 0, 32, 6))
        pygame.draw.rect(surf, GRAY, (4, 0, 4, 25)) # Side protection
        pygame.draw.rect(surf, GRAY, (32, 0, 4, 25))
        
        # Chest plate
        pygame.draw.rect(surf, GRAY, (5, 25, 30, 20))
        # Chest detail
        pygame.draw.rect(surf, DARK_GRAY, (15, 30, 10, 10))
        
        return surf

    def create_soldier_surface(self):
        # 40x60 pixel soldier
        surf = pygame.Surface((40, 60), pygame.SRCALPHA)
        
        # Colors
        UNIFORM_GREEN = (50, 100, 50)
        SKIN_COLOR = (255, 200, 150)
        GUN_BLACK = (20, 20, 20)
        BOOT_BLACK = (10, 10, 10)
        HELMET_GREEN = (40, 80, 40)
        
        # Legs
        pygame.draw.rect(surf, UNIFORM_GREEN, (10, 40, 8, 20)) # Left Leg
        pygame.draw.rect(surf, UNIFORM_GREEN, (22, 40, 8, 20)) # Right Leg
        pygame.draw.rect(surf, BOOT_BLACK, (8, 55, 12, 5)) # Left Boot
        pygame.draw.rect(surf, BOOT_BLACK, (20, 55, 12, 5)) # Right Boot
        
        # Body
        pygame.draw.rect(surf, UNIFORM_GREEN, (8, 20, 24, 25))
        
        # Head
        pygame.draw.rect(surf, SKIN_COLOR, (12, 5, 16, 15))
        
        # Helmet
        pygame.draw.rect(surf, HELMET_GREEN, (10, 2, 20, 8))
        pygame.draw.rect(surf, HELMET_GREEN, (12, 0, 16, 4))
        
        # Arms holding gun
        pygame.draw.rect(surf, UNIFORM_GREEN, (5, 22, 8, 15)) # Back arm
        pygame.draw.rect(surf, UNIFORM_GREEN, (20, 22, 15, 8)) # Front arm reaching out
        
        # Gun (Rifle)
        pygame.draw.rect(surf, GUN_BLACK, (15, 25, 30, 6)) # Barrel/Body
        pygame.draw.rect(surf, (60, 40, 20), (15, 25, 10, 6)) # Stock (Wood)
        pygame.draw.rect(surf, GUN_BLACK, (25, 31, 4, 6)) # Mag
        
        # Face details
        pygame.draw.rect(surf, BLACK, (22, 10, 2, 2)) # Eye
        
        return surf

    def create_tank_boss_surface(self):
        # 100x80 Tank
        surf = pygame.Surface((100, 80), pygame.SRCALPHA)
        
        TANK_BODY = (80, 100, 80)
        TANK_TREADS = (40, 40, 40)
        TANK_TURRET = (60, 90, 60)
        BARREL_GRAY = (50, 50, 50)
        
        # Treads
        pygame.draw.rect(surf, TANK_TREADS, (5, 50, 90, 25))
        # Tread wheels
        for i in range(5):
            pygame.draw.circle(surf, (20, 20, 20), (15 + i*18, 62), 8)
            
        # Main Body
        pygame.draw.rect(surf, TANK_BODY, (10, 30, 80, 25))
        pygame.draw.rect(surf, (60, 80, 60), (10, 30, 80, 5)) # Highlight
        
        # Turret
        pygame.draw.rect(surf, TANK_TURRET, (25, 10, 50, 25))
        
        # Main Cannon Barrel
        pygame.draw.rect(surf, BARREL_GRAY, (0, 15, 30, 10)) # Pointing Left
        pygame.draw.rect(surf, (30, 30, 30), (0, 13, 8, 14)) # Muzzle
        
        # Commander Hatch
        pygame.draw.rect(surf, (40, 60, 40), (45, 5, 20, 5))
        
        # Red Eye/Sensor (Boss feel)
        pygame.draw.rect(surf, RED, (30, 15, 5, 5))
        
        return surf

    def create_item_surface(self, item_type):
        surf = pygame.Surface((30, 30), pygame.SRCALPHA)
        if item_type == "armor":
            # Shield icon
            pygame.draw.polygon(surf, GRAY, [(5, 5), (25, 5), (25, 15), (15, 25), (5, 15)])
            pygame.draw.polygon(surf, WHITE, [(5, 5), (25, 5), (25, 15), (15, 25), (5, 15)], 2)
            # Text 'A'
            # (Simplification: just a shape)
        elif item_type == "gun":
            # Gun icon
            pygame.draw.rect(surf, BLACK, (5, 10, 20, 8))
            pygame.draw.rect(surf, BLACK, (5, 10, 5, 15))
        elif item_type == "health":
            # Health pack icon (Red Cross)
            pygame.draw.rect(surf, WHITE, (5, 5, 20, 20), border_radius=3)
            pygame.draw.rect(surf, RED, (12, 8, 6, 14))
            pygame.draw.rect(surf, RED, (8, 12, 14, 6))
            
        return surf

    def create_portrait(self, char_type):
        surf = pygame.Surface((100, 100), pygame.SRCALPHA)
        if char_type == "trump":
            # Orange face, blonde hair
            pygame.draw.rect(surf, (255, 170, 100), (10, 20, 80, 70), border_radius=10)
            pygame.draw.rect(surf, (255, 220, 100), (10, 10, 80, 20), border_radius=5) # Hair
            # Suit
            pygame.draw.rect(surf, (10, 10, 30), (0, 90, 100, 10))
            pygame.draw.rect(surf, RED, (45, 90, 10, 10)) # Tie
        elif char_type == "soldier":
            # Green helmet, masked
            pygame.draw.rect(surf, (255, 200, 150), (10, 30, 80, 60), border_radius=10) # Skin
            pygame.draw.rect(surf, (40, 80, 40), (10, 10, 80, 30), border_radius=5) # Helmet
            # Mask/Goggles
            pygame.draw.rect(surf, (20, 20, 20), (20, 40, 60, 15))
            pygame.draw.circle(surf, (0, 255, 0), (35, 47), 5) # Night vision eye
            pygame.draw.circle(surf, (0, 255, 0), (65, 47), 5)
        else: # Bear
            # White face
            pygame.draw.rect(surf, (245, 245, 255), (10, 20, 80, 70), border_radius=10)
            # Ears
            pygame.draw.circle(surf, (245, 245, 255), (20, 20), 15)
            pygame.draw.circle(surf, (245, 245, 255), (80, 20), 15)
            # Eyes/Nose
            pygame.draw.circle(surf, BLACK, (35, 50), 5)
            pygame.draw.circle(surf, BLACK, (65, 50), 5)
            pygame.draw.circle(surf, BLACK, (50, 65), 8)
        return surf

    def create_blocky_surface(self, width, height, color, border=False):
        surf = pygame.Surface((width, height), pygame.SRCALPHA)
        if border:
            pygame.draw.rect(surf, BLACK, (0, 0, width, height))
            pygame.draw.rect(surf, color, (2, 2, width-4, height-4))
        else:
            pygame.draw.rect(surf, color, (0, 0, width, height))
        return surf

    def create_circle_surface(self, radius, color):
        surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
        pygame.draw.circle(surf, color, (radius, radius), radius)
        return surf

# Global assets instance
assets = None

def load_assets():
    global assets
    assets = Assets()
