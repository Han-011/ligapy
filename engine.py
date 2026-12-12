import random
from models import MatchResult, Player, Team


def create_sample_teams() -> list[Team]:
    """Crea equipos base con jugadores para probar el simulador."""
    roster_data = [
        (
            "Alajuela Norte FC",
            82,
            78,
            [
                Player("Mateo Rojas", "DEL", 84),
                Player("Diego Solís", "MED", 81),
                Player("Kevin Mora", "DEF", 79),
                Player("Andrés Vega", "POR", 78),
            ],
        ),
        (
            "San Carlos Real",
            79,
            80,
            [
                Player("Lucas Castro", "DEL", 81),
                Player("Sebastián Núñez", "MED", 80),
                Player("David Herrera", "DEF", 81),
                Player("Brayan Salas", "POR", 79),
            ],
        ),
        (
            "Cartago Atlético",
            77,
            76,
            [
                Player("Gabriel Arias", "DEL", 79),
                Player("Tomás Vindas", "MED", 77),
                Player("Julián Quesada", "DEF", 76),
                Player("Esteban Alpízar", "POR", 75),
            ],
        ),
        (
            "Puntarenas Puerto",
            75,
            74,
            [
                Player("Samuel Brenes", "DEL", 78),
                Player("Isaac Navarro", "MED", 75),
                Player("Rolando Mena", "DEF", 74),
                Player("Kendall Cruz", "POR", 73),
            ],
        ),
    ]

    return [
        Team(name=name, attack=att, defense=defn, players=players)
        for name, att, defn, players in roster_data
    ]


def _pick_scorer(team: Team) -> Player | None:
    """Elige un anotador ponderado por posición y valoración."""
    if not team.players:
        return None

    position_weights = {
        "DEL": 5.0,
        "MED": 3.0,
        "DEF": 1.0,
        "POR": 0.15,
    }

    weights = [
        position_weights.get(player.position.upper(), 1.0) * (player.rating / 50.0)
        for player in team.players
    ]
    return random.choices(team.players, weights=weights, k=1)[0]


def _expected_goals(attack: int, defense: int, home_advantage: float = 0.0) -> float:
    """Calcula la media de goles esperados según ataque vs defensa."""
    diff = (attack - defense) / 25.0 + home_advantage
    expected = 1.35 * (1.0 + diff * 0.45)
    return max(0.25, min(expected, 3.6))


def simulate_match(home_team: Team, away_team: Team) -> MatchResult:
    """Simula un partido completo y actualiza estadísticas de equipos y jugadores."""
    home_xg = _expected_goals(home_team.attack, away_team.defense, home_advantage=0.18)
    away_xg = _expected_goals(away_team.attack, home_team.defense, home_advantage=0.0)

    # Aproximación discreta de goles por partido (0 a 5 goles por lado)
    home_goals = sum(1 for _ in range(5) if random.random() < home_xg / 5.0)
    away_goals = sum(1 for _ in range(5) if random.random() < away_xg / 5.0)

    scorers: list[str] = []

    for _ in range(home_goals):
        scorer = _pick_scorer(home_team)
        if scorer:
            scorer.goals += 1
            scorers.append(f"{scorer.name} ({home_team.name})")

    for _ in range(away_goals):
        scorer = _pick_scorer(away_team)
        if scorer:
            scorer.goals += 1
            scorers.append(f"{scorer.name} ({away_team.name})")

    home_team.played += 1
    away_team.played += 1
    home_team.goals_for += home_goals
    home_team.goals_against += away_goals
    away_team.goals_for += away_goals
    away_team.goals_against += home_goals

    if home_goals > away_goals:
        home_team.wins += 1
        away_team.losses += 1
    elif away_goals > home_goals:
        away_team.wins += 1
        home_team.losses += 1
    else:
        home_team.draws += 1
        away_team.draws += 1

    return MatchResult(
        home=home_team.name,
        away=away_team.name,
        home_goals=home_goals,
        away_goals=away_goals,
        scorers=scorers,
    )


def sort_standings(teams: list[Team]) -> list[Team]:
    """Ordena los equipos según criterio futbolístico estándar."""
    return sorted(
        teams,
        key=lambda t: (t.points, t.goal_diff, t.goals_for, t.name),
        reverse=True,
    )