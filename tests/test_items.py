"""Tests of the items and the traps"""

import unittest

from constants import BOMB_DAMAGE, MAX_HEALTH, MAX_TRAPS, GameState
from model.block import ItemBlock
from model.car import Car
from model.game_model import GameModel
from model.item import Banana, BlueShell, BombItem, Mushroom, Star, random_item
from model.race import Race
from model.road_tile import RoadTile
from model.track_object import BananaPeel, Bomb, OilSlick


class TestItems(unittest.TestCase):
    """Tests the item block, the items, the traps and what they drop on the track."""

    def setUp(self):
        """Creates a game with 2 cars and a race before each test"""
        self.game = GameModel()
        self.game.cars = [Car(2, 2), Car(8, 2)]
        self.game.race = Race(nb_checkpoints=1, start_tiles=[RoadTile(2, 2), RoadTile(8, 2)])

    def test_item_block_gives_one_item_only(self):
        ItemBlock().on_car_enter(0, self.game.cars[0], RoadTile(1, 1), self.game.race)
        first_item = self.game.race.items[0]
        self.assertIsNotNone(first_item)
        ItemBlock().on_car_enter(0, self.game.cars[0], RoadTile(1, 1), self.game.race)
        self.assertIs(self.game.race.items[0], first_item)  # still the same item

    def test_random_item_is_always_an_item(self):
        names = {random_item().get_name() for _ in range(200)}
        self.assertTrue(names <= {"mushroom", "banana", "bomb", "star", "rocket"})

    def test_mushroom_gives_speed(self):
        Mushroom().use(0, self.game)
        self.assertGreater(self.game.cars[0].speed, 0)

    def test_banana_and_bomb_are_dropped_on_the_track(self):
        Banana().use(0, self.game)
        BombItem().use(0, self.game)
        self.assertEqual(len(self.game.track_objects), 2)

    def test_banana_slows_the_first_car_and_disappears(self):
        car = self.game.cars[1]
        car.speed = 5.0
        peel = BananaPeel(car.x, car.y)
        peel.update(self.game.cars)
        self.assertLess(car.speed, 5.0)
        self.assertTrue(peel.is_done)

    def test_bomb_explodes_after_its_delay(self):
        car = self.game.cars[0]
        bomb = Bomb(car.x, car.y, delay=2)
        bomb.update(self.game.cars)
        self.assertEqual(car.health, MAX_HEALTH)  # not yet
        bomb.update(self.game.cars)
        self.assertEqual(car.health, MAX_HEALTH - BOMB_DAMAGE)

    def test_star_protects_from_damage(self):
        Star().use(0, self.game)
        self.game.cars[0].take_damage(50)
        self.assertEqual(self.game.cars[0].health, MAX_HEALTH)

    def test_blue_shell_drops_a_bomb_on_the_opponent(self):
        BlueShell().use(0, self.game)
        bomb = self.game.track_objects[0]
        opponent = self.game.cars[1]
        self.assertEqual((bomb.x, bomb.y), (opponent.x, opponent.y))

    def test_three_traps_per_player(self):
        self.game.state = GameState.RACING
        for _ in range(5):
            self.game.drop_trap(0, "oil")
        self.assertEqual(len(self.game.track_objects), MAX_TRAPS)  # only 3 were dropped
        self.assertEqual(self.game.race.traps_left[0], 0)
        self.assertEqual(self.game.race.traps_left[1], MAX_TRAPS)  # the other player still has his traps

    def test_oil_makes_the_car_slide(self):
        car = self.game.cars[1]
        car.speed = 4.0
        oil = OilSlick(car.x, car.y)
        oil.update(self.game.cars)
        self.assertNotEqual(car.get_sideways_speed(), 0)
        self.assertTrue(oil.is_done)


if __name__ == "__main__":
    unittest.main()