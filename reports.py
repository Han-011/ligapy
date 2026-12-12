from engine import sort_standings
from models import Team


def print_team_detail(team: Team) -> None:
    """Muestra estadísticas detalladas y plantilla de un equipo."""
    avg_for = team.goals_for / team.played if team.played else 0.0
    avg_against = team.goals_against / team.played if team.played else 0.0

    print("  Últimos resultados:")
    if team.recent_results:
        for item in team.recent_results:
            print(f"    - {item}")
    else:
        print("    - Sin partidos jugados aún.")

    print(f"\n=== FICHA DE EQUIPO: {team.name} ===")
    print(f"  Valoración -> Ataque: {team.attack} | Defensa: {team.defense}")
    print(
        f"  Liga       -> PJ: {team.played} | G: {team.wins} | E: {team.draws} | "
        f"P: {team.losses} | PTS: {team.points}"
    )
    print(
        f"  Goles      -> GF: {team.goals_for} ({avg_for:.2f}/PJ) | "
        f"GC: {team.goals_against} ({avg_against:.2f}/PJ) | DG: {team.goal_diff:+d}"
    )

    print("\n  Plantilla:")
    if not team.players:
        print("    Sin jugadores registrados.")
        return

    sorted_players = sorted(team.players, key=lambda p: (p.rating, p.goals), reverse=True)
    for idx, player in enumerate(sorted_players, start=1):
        print(
            f"    {idx}. {player.name:<20} [{player.position}] "
            f"VAL: {player.rating} | Goles: {player.goals}"
        )


def print_league_summary(teams: list[Team]) -> None:
    """Muestra indicadores destacados de la temporada."""
    print("\n=== RESUMEN DE LA LIGA ===")
    if not teams:
        print("  No hay equipos en la liga.")
        return

    ranked = sort_standings(teams)
    leader = ranked[0]
    best_attack = max(teams, key=lambda t: (t.goals_for, t.attack))
    best_defense = min(teams, key=lambda t: (t.goals_against, -t.defense))
    total_goals = sum(t.goals_for for t in teams)

    print(f"  Líder actual  : {leader.name} ({leader.points} pts)")
    print(f"  Más goleador  : {best_attack.name} ({best_attack.goals_for} GF)")
    print(f"  Menos vencido : {best_defense.name} ({best_defense.goals_against} GC)")
    print(f"  Goles en liga : {total_goals}")