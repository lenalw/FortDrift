import pygame

class CarSprite:
    def __init__(self, asset, name, car):
        # car images point up, but angle 0 means facing right in the model
        img = asset.get(name)
        image = pygame.transform.rotate(img, -90)

        self.image = image
        self.car = car


    def draw(self, screen):
        angle = self.car.angle
        x = self.car.x
        y = self.car.y

        #turn only the original image to keep the same image quality
        turned = pygame.transform.rotate(self.image, angle)
        # the rotated img is bigger than the original so center it on the car position
        new_pos = turned.get_rect(center = (x, y))
        screen.blit(turned, new_pos) 