"""Keys of each player and the action name they give (accelerate, left, banana...)"""

import pygame


# player 1 plays on the left of the keyboard: Z/W, Q/A, S, D (AZERTY and QWERTY)
PLAYER_1_KEYS = {
    pygame.K_z:      "accelerate",
    pygame.K_w:      "accelerate",
    pygame.K_s:      "reverse",
    pygame.K_LSHIFT: "brake",
    pygame.K_q:      "left",
    pygame.K_a:      "left",
    pygame.K_d:      "right",
}

# player 2 plays on the right of the keyboard: the arrows
PLAYER_2_KEYS = {
    pygame.K_UP:     "accelerate",
    pygame.K_DOWN:   "reverse",
    pygame.K_RSHIFT: "brake",
    pygame.K_LEFT:   "left",
    pygame.K_RIGHT:  "right",
}


class InputHandler:
    """Reads the keys held by one player and turns them into actions (accelerate, left...)."""

    def __init__(self, mapping: dict):
        """mapping: pygame key -> action name, ex: PLAYER_1_KEYS"""
        self.mapping = mapping

    def get_inputs(self) -> dict:
        """Returns a dict action -> True if one of its keys is held, ex: {"accelerate": True, ...}"""
        keys = pygame.key.get_pressed()
        p = {action: False for action in self.mapping.values()}

        for key, action in self.mapping.items():
            if keys[key]:
                p[action] = True  # two keys can give the same action (Z and W)

        return p


# keys to drop a trap behind the car: key -> (player index, trap)
# X C V and I O P are at the same place on AZERTY and QWERTY keyboards
TRAP_KEYS = {
    pygame.K_x: (0, "banana"),
    pygame.K_c: (0, "bomb"),
    pygame.K_v: (0, "oil"),
    pygame.K_i: (1, "banana"),
    pygame.K_o: (1, "bomb"),
    pygame.K_p: (1, "oil"),
}