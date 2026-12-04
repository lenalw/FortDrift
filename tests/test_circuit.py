"""Tests of the circuit loading"""

import os
import tempfile
import unittest

from model.block import Boost, Checkpoint
from model.circuit import Circuit


class TestCircuit(unittest.TestCase):
    """Tests the reading of a circuit file and the grouping of the checkpoints."""

    def load(self, text: str) -> Circuit:
        """Writes the text in a temporary file and loads it as a circuit."""
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as file:
            file.write(text)
        circuit = Circuit.from_file(file.name)
        os.remove(file.name)
        return circuit

    def test_size_and_terrains(self):
        circuit = self.load("RG\nDI\n")
        self.assertEqual((circuit.cols, circuit.rows), (2, 2))
        self.assertEqual(circuit.get_tile(1, 1).terrain, "ice")

    def test_blocks_are_objects(self):
        circuit = self.load("BR\n")
        self.assertIsInstance(circuit.get_tile(0, 0).block, Boost)

    def test_adjacent_checkpoints_are_one_checkpoint(self):
        # 2 tiles side by side + 1 tile alone = 2 checkpoints
        circuit = self.load("CCR\nRRC\n")
        self.assertEqual(circuit.nb_checkpoints, 2)
        self.assertIsInstance(circuit.get_tile(0, 0).block, Checkpoint)
        self.assertEqual(circuit.get_tile(0, 0).block.checkpoint_id,
                         circuit.get_tile(1, 0).block.checkpoint_id)

    def test_outside_the_map_is_none(self):
        circuit = self.load("RR\n")
        self.assertIsNone(circuit.get_tile(5, 5))


if __name__ == "__main__":
    unittest.main()