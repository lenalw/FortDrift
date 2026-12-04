"""Tests of the race rules"""

import unittest

from model.race import Race
from model.road_tile import RoadTile


class FakeCar:
    """Minimal car with only what Race uses: a position and a speed."""

    def __init__(self):
        """Puts the car at (0, 0) with some speed"""
        self.x = 0.0
        self.y = 0.0
        self.speed = 5.0


class TestRace(unittest.TestCase):
    """Tests the lap counting, the winner and the respawn of the Race class."""

    def setUp(self):
        """Creates a race of 2 laps with 2 checkpoints and 2 players before each test"""
        # 2 checkpoints, 2 laps to win, player 1 starts on tile (0, 0), player 2 on (0, 1)
        self.race = Race(nb_checkpoints=2, start_tiles=[RoadTile(0, 0), RoadTile(0, 1)], total_laps=2)
        self.tile = RoadTile(3, 4)

    def test_finish_without_checkpoints_does_not_count(self):
        self.race.cross_finish(0)
        self.assertEqual(self.race.laps[0], 0)

    def test_finish_after_all_checkpoints_adds_a_lap(self):
        self.race.validate_checkpoint(0, 0, self.tile)
        self.race.validate_checkpoint(0, 1, self.tile)
        self.race.cross_finish(0)
        self.assertEqual(self.race.laps[0], 1)

    def test_same_checkpoint_twice_counts_once(self):
        self.race.validate_checkpoint(0, 0, self.tile)
        self.race.validate_checkpoint(0, 0, self.tile)
        self.race.cross_finish(0)
        self.assertEqual(self.race.laps[0], 0)

    def test_first_player_to_finish_wins(self):
        for _ in range(2):
            self.race.validate_checkpoint(1, 0, self.tile)
            self.race.validate_checkpoint(1, 1, self.tile)
            self.race.cross_finish(1)
        self.assertEqual(self.race.winner, 1)
        self.assertTrue(self.race.is_finished())

    def test_respawn_goes_to_last_checkpoint_with_no_speed(self):
        car = FakeCar()
        self.race.validate_checkpoint(0, 0, self.tile)
        self.race.respawn(0, car)
        self.assertEqual((car.x, car.y), Race.tile_center(self.tile))
        self.assertEqual(car.speed, 0.0)

    def test_checkpoint_cancels_special_effects(self):
        self.race.block_actions(0, {"left", "right"})
        self.assertTrue(self.race.is_blocked(0, "left"))
        self.race.validate_checkpoint(0, 0, self.tile)
        self.assertFalse(self.race.is_blocked(0, "left"))


if __name__ == "__main__":
    unittest.main()