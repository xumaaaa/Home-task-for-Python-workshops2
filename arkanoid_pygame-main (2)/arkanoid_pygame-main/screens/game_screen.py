import pygame

from game.entities import Paddle, Ball, Bonus


def ApplyBonus(
    bonus: Bonus,
    paddle: Paddle,
    ball: Ball
) -> None:

    if bonus.type == "extend":

        paddle.extend()

    elif bonus.type == "shrink":

        paddle.shrink()

    elif bonus.type == "speed_up":

        ball.speed_up()

    elif bonus.type == "speed_down":

        ball.speed_down()


def run(
    screen: pygame.Surface,
    clock: pygame.time.Clock,
    level: int
) -> None:

    pass