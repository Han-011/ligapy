import json
import csv
from engine import sort_standings
from pathlib import Path

from models import Player, Team

DEFAULT_SAVE_PATH = Path("data") / "league.json"


def _clamp_rating(value: int) -> int:
    """Limita una valoración entre 1 y 99."""
    return max(1, min(99, value))


def create_custom_player(name: str, position: str, rating: int) -> Player:
    """Crea un jugador validando posición y valoración."""
    clean_name = name.strip() or "Jugador Sin Nombre"
    clean_pos = position.strip().upper()
    if clean_pos not in {"DEL", "MED", "DEF", "POR"}:
        clean_pos = "MED"
    return Player(name=clean_name, position=clean_pos, rating=_clamp_rating(rating))


def create_custom_team(
    name: str,
    attack: int,
    defense: int,
    players: list[Player] | None = None,
) -> Team:
    """Crea un equipo personalizado con o sin plantilla inicial."""
    clean_name = name.strip() or "Equipo Nuevo"
    return Team(
        name=clean_name,
        attack=_clamp_rating(attack),
        defense=_clamp_rating(defense),
        players=list(players) if players else [],
    )


def save_league(teams: list[Team], filepath: Path = DEFAULT_SAVE_PATH) -> Path:
    """Guarda el estado completo de la liga en un archivo JSON."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "teams": [
            {
                "name": team.name,
                "attack": team.attack,
                "defense": team.defense,
                "played": team.played,
                "wins": team.wins,
                "draws": team.draws,
                "losses": team.losses,
                "goals_for": team.goals_for,
                "goals_against": team.goals_against,
                "players": [
                    {
                        "name": player.name,
                        "position": player.position,
                        "rating": player.rating,
                        "goals": player.goals,
                    }
                    for player in team.players
                ],
            }
            for team in teams
        ]
    }
    filepath.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return filepath


def load_league(filepath: Path = DEFAULT_SAVE_PATH) -> list[Team] | None:
    """Carga la liga desde JSON si existe; devuelve None si no hay archivo."""
    if not filepath.exists():
        return None

    data = json.loads(filepath.read_text(encoding="utf-8"))
    loaded_teams: list[Team] = []

    for item in data.get("teams", []):
        players = [
            Player(
                name=p["name"],
                position=p["position"],
                rating=int(p.get("rating", 75)),
                goals=int(p.get("goals", 0)),
            )
            for p in item.get("players", [])
        ]
        loaded_teams.append(
            Team(
                name=item["name"],
                attack=int(item.get("attack", 75)),
                defense=int(item.get("defense", 75)),
                players=players,
                played=int(item.get("played", 0)),
                wins=int(item.get("wins", 0)),
                draws=int(item.get("draws", 0)),
                losses=int(item.get("losses", 0)),
                goals_for=int(item.get("goals_for", 0)),
                goals_against=int(item.get("goals_against", 0)),
            )
        )

    return loaded_teams
DEFAULT_CSV_PATH = Path("data") / "standings.csv"


def export_standings_csv(
    teams: list[Team], filepath: Path = DEFAULT_CSV_PATH
) -> Path:
    """Exporta la tabla de posiciones ordenada a un archivo CSV."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    ranked = sort_standings(teams)

    with filepath.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["Pos", "Equipo", "PJ", "G", "E", "P", "GF", "GC", "DG", "PTS"])
        for idx, team in enumerate(ranked, start=1):
            writer.writerow([
                idx,
                team.name,
                team.played,
                team.wins,
                team.draws,
                team.losses,
                team.goals_for,
                team.goals_against,
                team.goal_diff,
                team.points,
            ])

    return filepath