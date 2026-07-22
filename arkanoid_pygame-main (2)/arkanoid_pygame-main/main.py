import random
import pygame
import settings as cfg

from screens.game_screen import ApplyBonus

from game.entities import (
    Paddle,
    Brick,
    Ball,
    Bonus,
    POWER_UPS
)

from game.level import load_level


def _bounce_off_rect(
    ball: Ball,
    rect: pygame.Rect
):
    """Checks if the Ball collides with the given rect."""

    # Calculate ball's overlaps
    overlap_left = ball.rect.right - rect.left
    overlap_right = rect.right - ball.rect.left
    overlap_top = ball.rect.bottom - rect.top
    overlap_bottom = rect.bottom - ball.rect.top

    # Find the smallest overlap
    min_overlap = min(
        overlap_bottom,
        overlap_left,
        overlap_right,
        overlap_top
    )

    # Calculate the Ball's final velocities
    if min_overlap == overlap_top and ball.vy > 0:

        ball.rect.bottom = rect.top
        ball.vy *= -1

    elif min_overlap == overlap_bottom and ball.vy < 0:

        ball.rect.top = rect.bottom
        ball.vy *= -1

    elif min_overlap == overlap_left and ball.vx > 0:

        ball.rect.right = rect.left
        ball.vx *= -1

    elif min_overlap == overlap_right and ball.vx < 0:

        ball.rect.left = rect.right
        ball.vx *= -1


def _handle_ball_vs_bricks(
    ball: Ball,
    bricks: list[Brick],
    bonuses: list[Bonus],
) -> int:
    """
    Handles collision between Ball and Bricks.

    When a brick is destroyed, there is a random chance
    that a bonus will appear.
    """

    scored = 0

    for brick in bricks[:]:

        # Check collision
        if not ball.rect.colliderect(brick.rect):
            continue

        # Bounce ball from brick
        _bounce_off_rect(
            ball,
            brick.rect
        )

        # Indestructible brick
        if brick.hp == -1:
            continue

        # Damage brick
        brick.hit()

        # Check if brick is destroyed
        if brick.hp <= 0:

            # Random chance to create a bonus
            if random.random() < cfg.BONUS_PROBABILITY:

                # Choose random bonus type
                bonus_type = random.choice(
                    POWER_UPS
                )

                # Create bonus
                bonus = Bonus(
                    brick.rect.centerx,
                    brick.rect.bottom,
                    bonus_type
                )

                # Add bonus to the list
                bonuses.append(
                    bonus
                )

            # Remove destroyed brick
            bricks.remove(
                brick
            )

            # Add score
            scored += 10

    return scored


def _handle_ball_vs_paddle(
    ball: Ball,
    paddle: Paddle
) -> None:
    """
    Handles Ball bounce over the Paddle.
    """

    # Move ball above the paddle
    ball.rect.bottom = paddle.rect.top

    # Bounce ball upwards
    ball.vy = -abs(
        ball.vy
    )

    # Calculate where the ball hit the paddle
    offset = (
        ball.rect.centerx - paddle.rect.centerx
    ) / (
        paddle.rect.width / 2
    )

    # Maximum horizontal ball speed
    max_vx = cfg.MAX_BALL_SPEED_X

    # Change horizontal velocity depending
    # on the position where the ball hit
    ball.vx = max(
        -max_vx,
        min(
            max_vx,
            offset * max_vx
        )
    )


def main():

    # --------------------------------------------------
    # INITIALIZATION
    # --------------------------------------------------

    pygame.init()

    # Initialize mixer for sounds
    pygame.mixer.init()

    # Load background music
    pygame.mixer.music.load(
        str(
            cfg.ASSETS_DIR / "music.mp3"
        )
    )

    # Set music volume
    pygame.mixer.music.set_volume(
        cfg.MUSIC_VOLUME
    )

    # Start music
    pygame.mixer.music.play(
        -1
    )

    # Create game window
    screen = pygame.display.set_mode(
        (
            cfg.WIDTH,
            cfg.HEIGHT
        )
    )

    # Window title
    pygame.display.set_caption(
        "Arkanoid"
    )

    # Create clock
    clock = pygame.time.Clock()

    # --------------------------------------------------
    # GAME VARIABLES
    # --------------------------------------------------

    running = True

    # Mute state
    muted = False

    # Create Paddle
    paddle = Paddle()

    # Load level
    bricks, rows, cols = load_level(
        1
    )

    # Create Ball
    ball = Ball(
        cfg.WIDTH // 2,
        cfg.HEIGHT
    )

    # List of active bonuses
    bonuses = []

    # Font for Mute text
    font = pygame.font.Font(
        None,
        30
    )

    # --------------------------------------------------
    # MAIN GAME LOOP
    # --------------------------------------------------

    while running:

        # --------------------------------------------------
        # DRAW BACKGROUND
        # --------------------------------------------------

        screen.fill(
            cfg.BLACK
        )

        # --------------------------------------------------
        # EVENTS
        # --------------------------------------------------

        for event in pygame.event.get():

            # Close window
            if event.type == pygame.QUIT:

                running = False

            # Keyboard events
            elif event.type == pygame.KEYDOWN:

                # Press M to mute/unmute
                if event.key == pygame.K_m:

                    # Change mute state
                    muted = not muted

                    if muted:

                        # Mute all mixer sounds
                        pygame.mixer.pause()

                        # Set music volume to 0
                        pygame.mixer.music.set_volume(
                            0
                        )

                    else:

                        # Restore music volume
                        pygame.mixer.music.set_volume(
                            cfg.MUSIC_VOLUME
                        )

                        # Resume all mixer sounds
                        pygame.mixer.unpause()

        # --------------------------------------------------
        # UPDATE PADDLE
        # --------------------------------------------------

        keys = pygame.key.get_pressed()

        paddle.move(
            keys
        )

        # --------------------------------------------------
        # BALL VS BRICKS
        # --------------------------------------------------

        _handle_ball_vs_bricks(
            ball,
            bricks,
            bonuses
        )

        # --------------------------------------------------
        # BALL VS PADDLE
        # --------------------------------------------------

        if (
            ball.rect.colliderect(
                paddle.rect
            )
            and ball.vy > 0
        ):

            _handle_ball_vs_paddle(
                ball,
                paddle
            )

        # --------------------------------------------------
        # UPDATE BONUSES
        # --------------------------------------------------

        for bonus in bonuses[:]:

            # Move bonus down
            bonus.update()

            # Check collision between bonus and paddle
            if bonus.rect.colliderect(
                paddle.rect
            ):

                # Apply collected power-up
                ApplyBonus(
                    bonus,
                    paddle,
                    ball
                )

                # Remove collected bonus
                bonuses.remove(
                    bonus
                )

            # Remove bonus if it falls below screen
            elif bonus.rect.top > cfg.HEIGHT:

                bonuses.remove(
                    bonus
                )

        # --------------------------------------------------
        # UPDATE BALL
        # --------------------------------------------------

        ball.update()

        # --------------------------------------------------
        # DRAW BRICKS
        # --------------------------------------------------

        for brick in bricks:

            brick.draw(
                screen
            )

        # --------------------------------------------------
        # DRAW BONUSES
        # --------------------------------------------------

        for bonus in bonuses:

            bonus.draw(
                screen
            )

        # --------------------------------------------------
        # DRAW PADDLE
        # --------------------------------------------------

        paddle.draw(
            screen
        )

        # --------------------------------------------------
        # DRAW BALL
        # --------------------------------------------------

        ball.draw(
            screen
        )

        # --------------------------------------------------
        # DRAW MUTE STATUS
        # --------------------------------------------------

        if muted:

            mute_text = "MUTED"

        else:

            mute_text = "SOUND ON"

        text = font.render(
            f"Press M - {mute_text}",
            True,
            cfg.WHITE
        )

        screen.blit(
            text,
            (
                10,
                10
            )
        )

        # --------------------------------------------------
        # UPDATE SCREEN
        # --------------------------------------------------

        pygame.display.flip()

        # --------------------------------------------------
        # CONTROL FPS
        # --------------------------------------------------

        clock.tick(
            cfg.FPS
        )

    # --------------------------------------------------
    # QUIT GAME
    # --------------------------------------------------

    pygame.quit()


if __name__ == "__main__":

    main()  