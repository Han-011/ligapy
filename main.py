from collections.abc import Callable

from cup import run_knockout_cup
from engine import create_sample_teams, simulate_match, sort_standings
from models import MatchResult, Team
from reports import print_league_summary, print_team_detail
from storage import (
    DEFAULT_CSV_PATH,
    DEFAULT_SAVE_PATH,
    create_custom_player,
    create_custom_team,
    export_standings_csv,
    load_league,
    save_league,
)


def _read_int(prompt: str, default: int, min_val: int = 1, max_val: int = 99) -> int:
    """Lee un entero en consola con validación y valor por defecto."""
    raw = input(f"{prompt} [{default}]: ").strip()
    if not raw:
        return default
    try:
        value = int(raw)
        return max(min_val, min(max_val, value))
    except ValueError:
        print(f"Entrada no válida; se usará {default}.")
        return default


def generate_round_robin_matches(
    teams: list[Team], home_and_away: bool = False
) -> list[tuple[Team, Team]]:
    """Genera cruces de ida (todos contra todos) y opcionalmente vuelta."""
    fixtures: list[tuple[Team, Team]] = []
    for i in range(len(teams)):
        for j in range(i + 1, len(teams)):
            fixtures.append((teams[i], teams[j]))
    if home_and_away:
        for i in range(len(teams)):
            for j in range(i + 1, len(teams)):
                fixtures.append((teams[j], teams[i]))
    return fixtures


def print_match_result(result: MatchResult) -> None:
    """Imprime el marcador y los anotadores del partido."""
    print(f"  {result.home} {result.home_goals} - {result.away_goals} {result.away}")
    if result.scorers:
        print(f"    Goles: {', '.join(result.scorers)}")


def print_standings(teams: list[Team]) -> None:
    """Imprime la tabla de posiciones formateada."""
    ranked = sort_standings(teams)
    print("\n=== TABLA DE POSICIONES ===")
    print(f"{'#':<3} {'Equipo':<22} {'PJ':>2} {'G':>2} {'E':>2} {'P':>2} {'GF':>3} {'GC':>3} {'DG':>4} {'PTS':>4}")
    print("-" * 56)
    for idx, team in enumerate(ranked, start=1):
        print(
            f"{idx:<3} {team.name:<22} {team.played:>2} {team.wins:>2} "
            f"{team.draws:>2} {team.losses:>2} {team.goals_for:>3} "
            f"{team.goals_against:>3} {team.goal_diff:>+4} {team.points:>4}"
        )


def print_top_scorers(teams: list[Team]) -> None:
    """Imprime los goleadores del torneo."""
    scorers = [
        (player.name, team.name, player.position, player.goals)
        for team in teams
        for player in team.players
        if player.goals > 0
    ]
    scorers.sort(key=lambda item: item[3], reverse=True)

    print("\n=== TABLA DE GOLEADORES ===")
    if not scorers:
        print("  Aún no hay goles registrados.")
        return

    for idx, (name, team_name, pos, goals) in enumerate(scorers, start=1):
        print(f"  {idx}. {name} ({team_name}) [{pos}] - {goals} gol(es)")


def _simulate_cycle(teams: list[Team], home_and_away: bool = False) -> None:
    """Ejecuta un ciclo de liga de ida o de ida y vuelta."""
    if len(teams) < 2:
        print("Necesitas al menos 2 equipos para simular partidos.")
        return
    title = "RESULTADOS DE LA JORNADA (IDA Y VUELTA)" if home_and_away else "RESULTADOS DE LA JORNADA"
    fixtures = generate_round_robin_matches(teams, home_and_away=home_and_away)
    print(f"\n=== {title} ===")
    for home, away in fixtures:
        print_match_result(simulate_match(home, away))


def _add_team(teams: list[Team]) -> None:
    """Crea un equipo nuevo y lo agrega a la liga."""
    name = input("Nombre del nuevo equipo: ").strip()
    if not name:
        print("El nombre no puede estar vacío.")
        return
    attack = _read_int("Ataque (1-99)", 78)
    defense = _read_int("Defensa (1-99)", 76)
    new_team = create_custom_team(name=name, attack=attack, defense=defense)
    teams.append(new_team)
    print(f"Equipo '{new_team.name}' agregado (ATQ {new_team.attack} / DEF {new_team.defense}).")


def _add_player(teams: list[Team]) -> None:
    """Añade un jugador a un equipo existente."""
    if not teams:
        print("No hay equipos disponibles.")
        return

    print("\nElige un equipo:")
    for idx, team in enumerate(teams, start=1):
        print(f"  {idx}. {team.name} ({len(team.players)} jugadores)")

    choice = _read_int("Número de equipo", 1, min_val=1, max_val=len(teams))
    selected_team = teams[choice - 1]

    player_name = input("Nombre del jugador: ").strip()
    if not player_name:
        print("El nombre del jugador no puede estar vacío.")
        return

    position = input("Posición (DEL, MED, DEF, POR): ").strip().upper()
    rating = _read_int("Valoración (1-99)", 76)

    player = create_custom_player(name=player_name, position=position, rating=rating)
    selected_team.players.append(player)
    print(f"Fichado: {player.name} [{player.position}, {player.rating}] -> {selected_team.name}.")


def _inspect_team(teams: list[Team]) -> None:
    """Muestra la ficha y plantilla de un equipo elegido."""
    if not teams:
        print("No hay equipos disponibles.")
        return

    print("\nElige un equipo para ver su ficha:")
    for idx, team in enumerate(teams, start=1):
        print(f"  {idx}. {team.name}")

    choice = _read_int("Número de equipo", 1, min_val=1, max_val=len(teams))
    print_team_detail(teams[choice - 1])


def _print_menu() -> None:
    """Imprime el menú principal de LigaPy."""
    print("\n--- LIGAPY: MENÚ PRINCIPAL ---")
    print("1. Simular ciclo de partidos (ida)")
    print("2. Simular ciclo ida y vuelta")
    print("3. Ver tabla de posiciones")
    print("4. Ver tabla de goleadores")
    print("5. Ver ficha y plantilla de un equipo")
    print("6. Ver resumen de la liga")
    print("7. Crear nuevo equipo")
    print("8. Agregar jugador a un equipo")
    print("9. Jugar Copa (eliminación directa)")
    print("10. Guardar partida")
    print("11. Cargar partida guardada")
    print("12. Reiniciar liga (equipos base)")
    print("14. Exportar tabla a CSV")
    print("0. Salir")

def _show_recent_results(teams: list[Team]) -> None:
    """Muestra los resultados recientes registrados por equipo."""
    print("\n=== RESULTADOS RECIENTES POR EQUIPO ===")
    if not teams:
        print("  No hay equipos disponibles.")
        return
    for team in teams:
        print(f"\n{team.name}:")
        if team.recent_results:
            for line in team.recent_results:
                print(f"  - {line}")
        else:
            print("  - Sin partidos registrados.")


def run_app() -> None:
    teams = load_league() or create_sample_teams()
    if Path_loaded := (DEFAULT_SAVE_PATH.exists() and teams):
        print(f"Partida cargada automáticamente desde {DEFAULT_SAVE_PATH}.")

    running = True

    def _export_csv() -> None:
        path = export_standings_csv(teams)
        print(f"Tabla exportada a '{path}'.")

    def _exit() -> None:
        nonlocal running
        print("¡Hasta la próxima!")
        running = False

    def _save() -> None:
        path = save_league(teams)
        print(f"Liga guardada en '{path}'.")

    def _load() -> None:
        nonlocal teams
        loaded = load_league()
        if loaded:
            teams = loaded
            print(f"Partida cargada desde '{DEFAULT_SAVE_PATH}'.")
        else:
            print(f"No existe archivo guardado en '{DEFAULT_SAVE_PATH}'.")

    def _reset() -> None:
        nonlocal teams
        teams = create_sample_teams()
        print("Liga reiniciada con los equipos base.")

    actions: dict[str, Callable[[], None]] = {
        "1": lambda: _simulate_cycle(teams, home_and_away=False),
        "2": lambda: _simulate_cycle(teams, home_and_away=True),
        "3": lambda: print_standings(teams),
        "4": lambda: print_top_scorers(teams),
        "5": lambda: _inspect_team(teams),
        "6": lambda: print_league_summary(teams),
        "7": lambda: _add_team(teams),
        "8": lambda: _add_player(teams),
        "9": lambda: run_knockout_cup(teams),
        "10": _save,
        "11": _load,
        "12": _reset,
        "14": _export_csv,
        "0": _exit,
    }

    while running:
        _print_menu()
        option = input("Elige una opción: ").strip()
        handler = actions.get(option)
        if handler:
            handler()
        else:
            print("Opción no válida. Revisa las opciones del menú.")


if __name__ == "__main__":
    run_app()