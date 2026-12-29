import unittest
from unittest.mock import Mock, patch

import race_manager
from race_event import Race, Racer


class PlacementTests(unittest.TestCase):
    def setUp(self):
        racers = [Racer(car_number=i + 1) for i in range(4)]
        self.race = Race([], racers, 1, [False] * 4)

    def test_places_are_in_lane_order(self):
        self.assertEqual(self.race.get_placements([3, 1, 4, 2]).tolist(), [3, 1, 4, 2])

    def test_ties_share_a_place_without_skipping_the_next_place(self):
        for times, expected in [
            ([2, 1, 1, 3], [2, 1, 1, 3]),
            ([3, 2, 1, 2], [3, 2, 1, 2]),
            ([2, 2, 2, 2], [1, 1, 1, 1]),
        ]:
            with self.subTest(times=times):
                self.assertEqual(self.race.get_placements(times).tolist(), expected)

    def test_empty_and_unfinished_lanes_do_not_take_places(self):
        self.race.is_empty[1] = True
        self.assertEqual(self.race.get_placements([4, 1, 0, 3]).tolist(), [2, 0, 0, 1])
        self.assertEqual(self.race.get_placements([0, 1, -1, 0]).tolist(), [0, 0, 0, 0])

    def test_display_and_saved_results_agree(self):
        # The middle lanes have different counts but both display 2.500 seconds.
        counts = [12000, 10001, 10000, 0]
        gui = Mock(n_lanes=4, clock_rate=4000.0)
        gui.event.current_race = self.race
        gui.event.get_counts_for_race.return_value = counts
        with patch.multiple(race_manager, rm_gui=gui, race_count=[0] * 4, placements=[-1] * 4, create=True):
            race_manager.show_results()
            # The display uses zero-based indices, with -1 for no place.
            self.assertEqual(race_manager.placements, [1, 0, 0, -1])

        self.race.save_results(1, [3.0, 2.50025, 2.5, 0], counts)
        self.race.post_results_to_racers()
        places = [racer.race_positions[i] for i, racer in enumerate(self.race.racers)]
        self.assertEqual(places, [2, 1, 1, 0])
        self.assertEqual(self.race.racers[1].race_times[1], 2.50025)
