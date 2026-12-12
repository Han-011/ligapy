from dataclasses import dataclass, field


@dataclass
class Player:
    name: str
    position: str  # "DEL", "MED", "DEF", "POR"
    rating: int    # 1 a 99
    goals: int = 0


@dataclass
class Team:
    from dataclasses import dataclass, field


@dataclass
class Team:
    name: str
    attack: int
    defense: int
    players: list[Player] = field(default_factory=list)
    played: int = 0
    wins: int = 0
    draws: int = 0
    losses: int = 0
    goals_for: int = 0
    goals_against: int = 0
    recent_results: list[str] = field(default_factory=list)

    @property
    def points(self) -> int:
        return self.wins * 3 + self.draws

    @property
    def goal_diff(self) -> int:
        return self.goals_for - self.goals_against


@dataclass
class MatchResult:
    home: str
    away: str
    home_goals: int
    away_goals: int
    scorers: list[str] = field(default_factory=list)