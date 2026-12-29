import pygame

pygame.init()
SCREEN = WIDTH, HEIGHT = 288, 512

TILE_WIDTH = WIDTH // 4
TILE_HEIGHT = 130

#COLORS
# COLORS
PINK_PALETTE = [
    (250, 218, 221),  # Light pink
    (245, 194, 199),  # Rose pink
    (245, 226, 202),  # Cream
    (215, 184, 153),  # Light brown
    (139, 94, 60),     # Dark brown
    (225, 160, 170)   # Dark Pink
]

LIGHT_PINK = PINK_PALETTE[0]
ROSE_PINK = PINK_PALETTE[1]
CREAM = PINK_PALETTE[2]
LIGHT_BROWN = PINK_PALETTE[3]
DARK_BROWN = PINK_PALETTE[4]
DARK_PINK = PINK_PALETTE[5]

#OOP for tiles

class Tile(pygame.sprite.Sprite): #inhereting from sprite class
    def __init__(self, x, y, win):
        super(Tile, self).__init__()

        self.win = win
        self.x, self.y = x, y
        self.color = DARK_PINK

        self.surface = pygame.Surface((TILE_WIDTH, TILE_HEIGHT), pygame.SRCALPHA)
        self.rect = self.surface.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.center = TILE_WIDTH //2, TILE_HEIGHT //2 + 15

    def update(self, speed):
        self.rect.y += speed
        if self.rect.y >= HEIGHT: #destoy tile once off screen
            self.kill()
            return

        pygame.draw.rect(self.surface, self.color, (0,0, TILE_WIDTH, TILE_HEIGHT))
        pygame.draw.rect(self.surface, DARK_BROWN, (0,0, TILE_WIDTH, TILE_HEIGHT), 3)
        pygame.draw.rect(self.surface, LIGHT_BROWN, (4,4, TILE_WIDTH - 8, TILE_HEIGHT - 8), 3)
        
        self.win.blit(self.surface, self.rect)


