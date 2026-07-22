import pygame

import settings as cfg
POWER_UPS = [
    "extend",
    "shrink",
    "speed_up",
    "speed_down",
]

class Paddle:
    """ Our main player, Paddle, moves only horizontally. """

    def __init__(self) -> None:
        self.rect = pygame.Rect(0, 0, cfg.PADDLE_WIDTH, cfg.PADDLE_HEIGHT)
        self.rect.midbottom = (cfg.WIDTH // 2, cfg.HEIGHT - 20)
        self.speed = cfg.PADDLE_SPEED
        self.vx = 0
        self.extended = False
        self.original_width = cfg.PADDLE_WIDTH

    def move(self, keys: pygame.key.ScancodeWrapper):
        """ Moves the Paddle if the key is pressed. """
        self.vx = 0
        if keys[pygame.K_LEFT]:
            self.vx = -self.speed
        elif keys[pygame.K_RIGHT]:
            self.vx = self.speed
        
        self.rect.x += self.vx

        # Restrict the Paddle's movement
        if self.rect.left < cfg.FIELD_LEFT:
            self.rect.left = cfg.FIELD_LEFT
        if self.rect.right > cfg.FIELD_RIGHT:
            self.rect.right = cfg.FIELD_RIGHT

    def extend(self) -> None:
        """Makes the paddle wider."""

        new_width = min(
            self.rect.width + 40,
            cfg.PADDLE_MAX_WIDTH
        )

        center = self.rect.centerx

        self.rect.width = new_width
        self.rect.centerx = center

        self.extended = True


    def shrink(self) -> None:
        """Makes the paddle smaller."""

        new_width = max(
            self.rect.width - 40,
            cfg.PADDLE_MIN_WIDTH
        )

        center = self.rect.centerx

        self.rect.width = new_width
        self.rect.centerx = center

        self.extended = False

    def draw(self, screen: pygame.Surface) -> None:
        """ Renders the Paddle on the screen. """
        pygame.draw.rect(screen, cfg.PADDLE_COLOR, self.rect, border_radius=5)


class Brick:
    """
        Class for Game's brick.

        HP = -1: Level Boundary
        HP = 0: Indestructable
        HP = 1, 2: One / Two hit
    """
    
    def __init__(self, col: int, row: int, hp: int) -> None:
        self.hp = hp
        self.color = cfg.BRICK_COLORS[hp]
        self.rect = pygame.Rect(
            cfg.FIELD_LEFT + col * cfg.BRICK_WIDTH,
            cfg.TOP_OFFSET + row * cfg.BRICK_HEIGHT,
            cfg.BRICK_WIDTH,
            cfg.BRICK_HEIGHT,
        )

    def draw(self, screen: pygame.Surface) -> None:
        """ Renders a Brick in a certain row and col. """
        pygame.draw.rect(screen, self.color, self.rect)
        pygame.draw.rect(screen, cfg.DARK_GRAY, self.rect, 2)
    
    def hit(self) -> None:
        """ Handles the Brick Hit. """
        if self.hp > 0:
            self.hp -= 1
            if self.hp > 0:
                self.color = cfg.BRICK_COLORS[self.hp]
                return
        return


class Bonus:
    """Bonus that falls down after a brick is destroyed."""

    def __init__(self, x: int, y: int, bonus_type: str) -> None:
        self.type = bonus_type
        self.size = cfg.BONUS_SIZE

        self.rect = pygame.Rect(
            x - self.size // 2,
            y,
            self.size,
            self.size,
        )

        self.speed = cfg.BONUS_SPEED

    def update(self) -> None:
        """Moves the bonus down."""
        self.rect.y += self.speed

    def draw(self, screen: pygame.Surface) -> None:
        """Draws the bonus."""

        colors = {
            "extend": cfg.GREEN,
            "shrink": cfg.RED,
            "speed_up": cfg.YELLOW,
            "speed_down": cfg.CYAN,
        }

        color = colors.get(self.type, cfg.WHITE)

        pygame.draw.rect(
            screen,
            color,
            self.rect,
            border_radius=5,
        )

        font = pygame.font.Font(None, 18)

        letters = {
            "extend": "+",
            "shrink": "-",
            "speed_up": "↑",
            "speed_down": "↓",
        }

        text = font.render(
            letters.get(self.type, "?"),
            True,
            cfg.BLACK,
        )

        text_rect = text.get_rect(
            center=self.rect.center
        )

        screen.blit(text, text_rect)

class Ball:
    """ Ball Actor class. """

    def __init__(self, x: int, y: int) -> None:
        self.radius = cfg.BALL_RADIUS
        self.rect = pygame.Rect(
            x - self.radius,
            y - self.radius,
            2 * self.radius,
            2 * self.radius,
        )
        self.vx = cfg.BALL_SPEED_X
        self.vy = cfg.BALL_SPEED_Y

        self.base_speed_x = abs(cfg.BALL_SPEED_X)
        self.base_speed_y = abs(cfg.BALL_SPEED_Y)

    def update(self) -> None:
        """ Updates the Ball's position for the each frame. """
        self.rect.x += self.vx
        self.rect.y += self.vy

    def speed_up(self) -> None:
        """Increases the ball speed."""

        self.vx *= cfg.SPEED_UP_FACTOR
        self.vy *= cfg.SPEED_UP_FACTOR

        self._limit_speed()

    def speed_down(self) -> None:
        """Decreases the ball speed."""

        self.vx *= cfg.SPEED_DOWN_FACTOR
        self.vy *= cfg.SPEED_DOWN_FACTOR

        self._limit_speed()


    def _limit_speed(self) -> None:
        """Keeps ball speed inside allowed limits."""

        speed_x = abs(self.vx)
        speed_y = abs(self.vy)

        max_speed = max(speed_x, speed_y)

        if max_speed > cfg.BALL_MAX_SPEED:
            factor = cfg.BALL_MAX_SPEED / max_speed

            self.vx *= factor
            self.vy *= factor

        min_speed = min(
            abs(self.vx),
            abs(self.vy)
        )

        if min_speed < cfg.BALL_MIN_SPEED:
            if self.vx != 0:
                self.vx = (
                    cfg.BALL_MIN_SPEED
                    if self.vx > 0
                    else -cfg.BALL_MIN_SPEED
                )

            if self.vy != 0:
                self.vy = (
                    cfg.BALL_MIN_SPEED
                    if self.vy > 0
                    else -cfg.BALL_MIN_SPEED
                )

    def draw(self, screen: pygame.surface) -> None:
        """ Renders the Ball. """
        colour = cfg.BALL_COLOR
        pygame.draw.circle(screen, colour, self.rect.center, self.radius)