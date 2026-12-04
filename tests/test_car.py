"""Tests of the car physics"""

import unittest

from constants import CAR_MAX_SPEED, WALL_BOUNCE, CAR_COLLISION_RADIUS
from model.car import Car, Speedster, Heavy, get_car_class
from model.terrain import get_terrain


def road_everywhere(x, y):
    """terrain_at for a circuit made only of road"""
    return get_terrain("road")


def grass_everywhere(x, y):
    """terrain_at for a circuit made only of grass"""
    return get_terrain("grass")


class TestCarDriving(unittest.TestCase):
    """Tests the controls of the car: accelerate, brake, turn."""

    def setUp(self):
        """Creates a stopped car before each test"""
        self.car = Car(0, 0)

    def test_velocity_splits_into_forward_and_sideways(self):
        self.car.angle = 37
        self.car.set_velocity(3.0, 1.0)
        self.assertAlmostEqual(self.car.get_forward_speed(), 3.0)
        self.assertAlmostEqual(self.car.get_sideways_speed(), 1.0)

    def test_setting_speed_removes_the_sliding(self):
        self.car.set_velocity(2.0, 1.0)
        self.car.speed = 4.0
        self.assertAlmostEqual(self.car.speed, 4.0)
        self.assertAlmostEqual(self.car.get_sideways_speed(), 0.0)

    def test_accelerate_never_goes_above_max_speed(self):
        self.car.speed = CAR_MAX_SPEED
        self.car.accelerate()
        self.assertLessEqual(self.car.speed, CAR_MAX_SPEED)

    def test_brake_stops_at_zero_going_forward(self):
        self.car.speed = 0.05
        self.car.brake()
        self.assertEqual(self.car.speed, 0.0)

    def test_brake_stops_at_zero_going_backward(self):
        self.car.speed = -0.05
        self.car.brake()
        self.assertEqual(self.car.speed, 0.0)

    def test_cannot_turn_when_stopped(self):
        self.car.turn(1)
        self.assertEqual(self.car.angle, 0.0)

    def test_turning_is_weaker_at_low_speed(self):
        self.car.speed = 0.5
        self.car.turn(1)
        self.assertAlmostEqual(self.car.angle, self.car.turn_speed * 0.5)

    def test_steering_flips_when_reversing(self):
        self.car.speed = -1.5
        self.car.turn(1)
        self.assertLess(self.car.angle, 0.0)


class TestCarGripAndDrift(unittest.TestCase):
    """Tests the grip of the tires, the drift and the handbrake."""

    def setUp(self):
        """Creates a stopped car before each test"""
        self.car = Car(0, 0)

    def test_grip_cancels_a_small_sideways_speed(self):
        self.car.set_velocity(3.0, 0.05)
        self.car.update(road_everywhere)
        self.assertFalse(self.car.is_drifting)
        self.assertAlmostEqual(self.car.get_sideways_speed(), 0.0)

    def test_a_big_sideways_speed_makes_the_car_drift(self):
        self.car.set_velocity(3.0, 1.0)
        self.car.update(road_everywhere)
        self.assertTrue(self.car.is_drifting)

    def test_grass_drifts_more_easily_than_road(self):
        # same sideways speed: the road holds it, the grass does not
        on_road = Car(0, 0)
        on_road.set_velocity(1.0, 0.1)
        on_road.update(road_everywhere)

        on_grass = Car(0, 0)
        on_grass.set_velocity(1.0, 0.1)
        on_grass.update(grass_everywhere)

        self.assertFalse(on_road.is_drifting)
        self.assertTrue(on_grass.is_drifting)

    def test_braking_while_sliding_makes_the_car_drift(self):
        self.car.set_velocity(3.0, 0.1)   # held by the road without braking
        self.car.brake()                  # handbrake: less grip for this frame
        self.car.update(road_everywhere)
        self.assertTrue(self.car.is_drifting)


class TestCarCollisions(unittest.TestCase):
    """Tests the bounce on walls and between two cars."""

    def test_car_bounces_off_a_wall(self):
        car = Car(0, 0)
        wall_x = car.x + CAR_COLLISION_RADIUS + 2

        def wall_on_the_right(x, y):
            """Returns a wall on the right of wall_x, road everywhere else"""
            return get_terrain("wall") if x >= wall_x else get_terrain("road")

        start_x = car.x
        car.vx = 3.0
        car.move(wall_on_the_right)
        self.assertEqual(car.x, start_x)                     # did not go into the wall
        self.assertAlmostEqual(car.vx, -3.0 * WALL_BOUNCE)   # sent back, slower

    def test_cars_far_apart_do_not_collide(self):
        car, other = Car(0, 0), Car(5, 5)
        car.vx = 3.0
        car.collide_with(other, road_everywhere)
        self.assertEqual(car.vx, 3.0)
        self.assertEqual(other.vx, 0.0)

    def test_a_heavy_car_is_pushed_less(self):
        def hit_a_stopped_car(target: Car) -> float:
            """A Classic drives into a stopped car: returns the speed the target gets"""
            car = Car(0, 0)
            target.x, target.y = car.x + CAR_COLLISION_RADIUS, car.y
            car.vx = 3.0
            car.collide_with(target, road_everywhere)
            return target.vx

        self.assertLess(hit_a_stopped_car(Heavy(0, 0)), hit_a_stopped_car(Car(0, 0)))

    def test_cars_are_pushed_apart(self):
        car, other = Car(0, 0), Car(0, 0)
        other.x = car.x + 5   # almost on top of each other
        car.collide_with(other, road_everywhere)
        self.assertAlmostEqual(other.x - car.x, 2 * CAR_COLLISION_RADIUS)


class TestCarPresets(unittest.TestCase):
    """Tests that each car type gets the right preset."""

    def test_car_type_gives_its_preset(self):
        self.assertIs(get_car_class("supercar/red"), Speedster)
        self.assertIs(get_car_class("firetruck/red"), Heavy)

    def test_unknown_type_is_a_classic_car(self):
        self.assertIs(get_car_class("sedan/orange"), Car)

    def test_presets_change_the_stats(self):
        self.assertGreater(Speedster.acceleration, Car.acceleration)
        self.assertGreater(Heavy.mass, Car.mass)


if __name__ == "__main__":
    unittest.main()
