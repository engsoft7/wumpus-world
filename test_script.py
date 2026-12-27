"""Testes do jogo: python3 -m unittest"""
import io
import random
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from script import WumpusWorld


def empty_world(size=4):
    game = WumpusWorld(size)
    game.world = [[0] * size for _ in range(size)]
    return game


def screen(game, **options):
    out = io.StringIO()
    with patch("os.system"), redirect_stdout(out):
        game.display_world(**options)
    return out.getvalue()


class WumpusWorldTest(unittest.TestCase):
    def test_every_world_can_be_won(self):
        for seed in range(3000):
            random.seed(seed)
            game = WumpusWorld(4 + seed % 2)
            self.assertTrue(game.gold_is_reachable(), f"semente {seed}")

    def test_pits_around_the_start_block_the_gold(self):
        game = empty_world()
        game.world[0][1] = game.world[1][0] = game.PIT
        game.world[3][3] = game.GOLD
        self.assertFalse(game.gold_is_reachable())

    def test_map_shows_where_the_player_has_been(self):
        game = empty_world()
        game.world[1][0] |= game.BREEZE
        game.player_direction = 2
        game.move_forward()
        game.move_forward()
        board = screen(game)
        self.assertIn("⬜", board)
        self.assertIn("💨", board)
        self.assertEqual(board.count("❓"), 13)

    def test_debug_map_shows_the_whole_5x5_world(self):
        game = empty_world(5)
        game.world[4][4] = game.GOLD
        with patch("builtins.input", side_effect=["", "m", "", "q", ""]), patch("os.system"):
            out = io.StringIO()
            with redirect_stdout(out):
                game.play()
        debug = out.getvalue().split("MAPA COMPLETO")[1].split("Comando")[0]
        self.assertIn("💰", debug)

    def test_gold_and_escape(self):
        game = empty_world()
        game.world[0][0] = game.GOLD
        self.assertTrue(game.grab_gold())
        self.assertTrue(game.climb_out())
        self.assertTrue(game.victory)
        self.assertEqual(game.score, 2000)

    def test_arrow_kills_the_wumpus_in_line(self):
        game = empty_world()
        game.world[0][3] = game.WUMPUS
        game.turn_right()
        self.assertTrue(game.shoot_arrow())
        self.assertFalse(game.world[0][3] & game.WUMPUS)
        self.assertFalse(game.shoot_arrow())


if __name__ == "__main__":
    unittest.main()
