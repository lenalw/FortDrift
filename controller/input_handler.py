import pygame


PLAYER_1_KEYS = {
    pygame.K_UP:    "accelerate",
    pygame.K_DOWN:  "reverse",
    pygame.K_RSHIFT: "brake",
    pygame.K_LEFT:  "left",
    pygame.K_RIGHT: "right",
}

PLAYER_2_KEYS = {
    pygame.K_z:      "accelerate",
    pygame.K_s:      "reverse",
    pygame.K_LSHIFT: "brake",
    pygame.K_q:      "left",
    pygame.K_d:      "right",
}



class InputHandler:

    def __init__(self, mapping: dict):
        self.mapping = mapping

    def get_inputs(self) -> dict:
        keys = pygame.key.get_pressed()
        p = {action: False for action in self.mapping.values()}

        for key, action in self.mapping.items():
            if keys[key]:
                p[action] = True

        return p
