public class LeagueTeam {
    public static final int MIN_SCORE = 0;
    public static final int DEF_SCORE = 0;

    private String _name;
    private int _points;
    private int _goals;

    public LeagueTeam(String name, int points, int goals) {
        _name = name;
        if (points >= MIN_SCORE) {
            _points = points;
        } else {
            _points = DEF_SCORE;
        }
        if (goals >= MIN_SCORE) {
            _goals = goals;
        } else {
            _goals = DEF_SCORE;
        }
    }

    public int getPoints() {
        return _points;
    }

    public int getGoals() {
        return _goals;
    }

    public boolean equals(LeagueTeam other) {
        return _name.equals(other._name) && _points == other._points && _goals == other._goals;
    }

    public boolean ahead(LeagueTeam other) {
        return _points > other._points || (_points == other._points && _goals > other._goals);
    }

    public boolean behind(LeagueTeam other) {
        return other.ahead(this);
    }
}
