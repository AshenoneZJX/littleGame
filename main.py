# Placeholder for main game loop
import pygame
from settings import *
from levels import LevelManager

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    
    level_manager = LevelManager(screen)
    
    running = True
    while running:
        clock.tick(FPS)
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            level_manager.handle_event(event)
            
        # Update
        level_manager.update()
        
        # Draw
        screen.fill(BLACK)
        level_manager.draw()
        
        pygame.display.flip()
        
    pygame.quit()

if __name__ == "__main__":
    main()
