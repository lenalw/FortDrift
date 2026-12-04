"""Tests of the blocks"""

import unittest

from constants import CAR_MAX_SPEED, MAX_HEALTH
from model.block import (Barrel, Boost, BOOST_SPEED, BrakeLock, EngineOff, Repair, Reset,
                         SteeringLock, create_block)
from model.car import Car
from model.race import Race
from model.road_tile import RoadTile


class TestBlocks(unittest.TestCase):
    """Tests the effect of each block when a car enters its tile, and the HP of the cars."""

    def setUp(self):
        """Creates a race, a tile and a car before each test"""
        self.race = Race(nb_checkpoints=1, start_tiles=[RoadTile(0, 0)])
        self.tile = RoadTile(1, 1)
        self.car = Car(0, 0)

    def test_create_block_builds_the_right_class(self):
        self.assertIsInstance(create_block("boost"), Boost)
        self.assertIsInstance(create_block("steering_lock"), SteeringLock)
        self.assertEqual(create_block("start_2").get_name(), "start_2")

    def test_unknown_block_raises_an_error(self):
        with self.assertRaises(ValueError):
            create_block("rocket")

    def test_boost_gives_speed(self):
        self.car.speed = 2.0
        Boost().on_car_enter(0, self.car, self.tile, self.race)
        self.assertAlmostEqual(self.car.speed, BOOST_SPEED)

    def test_special_blocks_forbid_their_actions(self):
        for block in (SteeringLock(), BrakeLock(), EngineOff()):
            block.on_car_enter(0, self.car, self.tile, self.race)
        for action in ("left", "right", "brake", "reverse", "accelerate"):
            self.assertTrue(self.race.is_blocked(0, action))

    def test_reset_cancels_the_effects(self):
        EngineOff().on_car_enter(0, self.car, self.tile, self.race)
        Reset().on_car_enter(0, self.car, self.tile, self.race)
        self.assertFalse(self.race.is_blocked(0, "accelerate"))

    def test_damaged_car_is_slower(self):
        self.car.take_damage(50)
        self.assertLess(self.car.get_max_speed(), CAR_MAX_SPEED)

    def test_health_never_goes_below_zero(self):
        self.car.take_damage(MAX_HEALTH + 50)
        self.assertEqual(self.car.health, 0)

    def test_barrel_then_repair(self):
        Barrel().on_car_enter(0, self.car, self.tile, self.race)
        self.assertLess(self.car.health, MAX_HEALTH)
        Repair().on_car_enter(0, self.car, self.tile, self.race)
        self.assertEqual(self.car.health, MAX_HEALTH)


if __name__ == "__main__":
    unittest.main()