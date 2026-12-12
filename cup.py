import random

from engine import _expected_goals, _pick_scorer
from models import Team


def _simulate_cup_match(home_team: Team, away_team: Team) -> tuple[Team, Team, str, str | None]:
    """Simula un partido de eliminación directa; si hay empate, define por penales."""
    home_xg = _expected_goals(home_team.attack, away_team.defense, home_advantage=0.15)
    away_xg = _expected_goals(away_team.attack, home_team.defense, home_advantage=0.0)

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

    penalty_note: str | None = None

    if home_goals > away_goals:
        winner, loser = home_team, away_team
    elif away_goals > home_goals:
        winner, loser = away_team, home_team
    else:
        home_pens, away_pens = 0, 0
        while home_pens == away_pens:
            home_pens = sum(1 for _ in range(5) if random.random() < 0.76)
            away_pens = sum(1 for _ in range(5) if random.random() < 0.76)
        penalty_note = f"Penales: {home_team.name} {home_pens}-{away_pens} {away_team.name}"
        if home_pens > away_pens:
            winner, loser = home_team, away_team
        else:
            winner, loser = away_team, home_team

    scorers_text = f" | Goles: {', '.join(scorers)}" if scorers else ""
    summary = (
        f"{home_team.name} {home_goals} - {away_goals} {away_team.name}"
        f"{scorers_text}"
    )
    if penalty_note:
        summary += f" ({penalty_note})"

    return winner, loser, summary, penalty_note


def _round_label(num_teams: int) -> str:
    """Devuelve el nombre legible de la ronda según cuántos equipos quedan."""
    labels = {
        2: "FINAL",
        4: "SEMIFINALES",
        8: "CUARTOS DE FINAL",
        16: "OCTAVOS DE FINAL",
    }
    return labels.get(num_teams, f"RONDA DE {num_teams}")


def run_knockout_cup(teams: list[Team]) -> Team | None:
    """Ejecuta un torneo de eliminación directa y devuelve el campeón."""
    if len(teams) < 2:
        print("Necesitas al menos 2 equipos para jugar la copa.")
        return None

    contenders = list(teams)
    random.shuffle(contenders)

    # Si hay cantidad impar de equipos, el último avanza directo ("bye") en la primera ronda
    round_num = 1
    while len(contenders) > 1:
        label = _round_label(len(contenders))
        print(f"\n=== COPA LIGAPY - {label} (Ronda {round_num}) ===")

        next_round: list[Team] = []
        if len(contenders) % 2 == 1:
            bye_team = contenders.pop()
            print(f"  * {bye_team.name} avanza directo a la siguiente ronda.")
            next_round.append(bye_team)

        for i in range(0, len(contenders), 2):
            home_team = contenders[i]
            away_team = contenders[i + 1]
            winner, _, summary, _ = _simulate_cup_match(home_team, away_team)
            print(f"  {summary} -> Pasa {winner.name}")
            next_round.append(winner)

        contenders = next_round
        round_num += 1

    champion = contenders[0]
    print(f"\nCAMPEÓN DE LA COPA LIGAPY: {champion.name}")
    return champion