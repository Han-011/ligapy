import tempfile
import unittest
from pathlib import Path

from cup import run_knockout_cup
from engine import create_sample_teams, simulate_match, sort_standings
from models import Player, Team
from storage import create_custom_player, create_custom_team, load_league, save_league


class TestLigaPy(unittest.TestCase):
    def test_standings_sorting_by_points_and_goal_diff(self) -> None:
        t1 = Team(name="Alpha", attack=80, defense=80, wins=2, goals_for=5, goals_against=1)
        t2 = Team(name="Beta", attack=80, defense=80, wins=2, goals_for=4, goals_against=2)
        t3 = Team(name="Gamma", attack=80, defense=80, draws=1, goals_for=1, goals_against=2)

        ordered = sort_standings([t3, t2, t1])
        self.assertEqual([t.name for t in ordered], ["Alpha", "Beta", "Gamma"])

    def test_simulate_match_updates_stats_and_goals(self) -> None:
        home = Team(
            name="Local FC",
            attack=85,
            defense=80,
            players=[Player("Delantero A", "DEL", 86)],
        )
        away = Team(
            name="Visita FC",
            attack=75,
            defense=75,
            players=[Player("Delantero B", "DEL", 78)],
        )

        result = simulate_match(home, away)
        self.assertEqual(home.played, 1)
        self.assertEqual(away.played, 1)
        self.assertEqual(home.goals_for, result.home_goals)
        self.assertEqual(away.goals_for, result.away_goals)
        self.assertEqual(sum(p.goals for p in home.players), result.home_goals)
        self.assertEqual(sum(p.goals for p in away.players), result.away_goals)

    def test_save_and_load_league_json(self) -> None:
        teams = [
            create_custom_team(
                "Club Prueba",
                attack=82,
                defense=79,
                players=[create_custom_player("Ana Cruz", "MED", 83)],
            )
        ]
        teams[0].wins = 1
        teams[0].played = 1
        teams[0].goals_for = 2
        teams[0].players[0].goals = 2

        with tempfile.TemporaryDirectory() as tmp_dir:
            save_path = Path(tmp_dir) / "test_league.json"
            save_league(teams, filepath=save_path)
            loaded = load_league(filepath=save_path)

        self.assertIsNotNone(loaded)
        assert loaded is not None
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0].name, "Club Prueba")
        self.assertEqual(loaded[0].points, 3)
        self.assertEqual(loaded[0].players[0].goals, 2)

    def test_knockout_cup_returns_champion(self) -> None:
        teams = create_sample_teams()
        champion = run_knockout_cup(teams)
        self.assertIsNotNone(champion)
        assert champion is not None
        self.assertIn(champion, teams)


if __name__ == "__main__":
    unittest.main()