public class BasketScore {
    public static final int MIN_POINTS = 0;
    public static final int DEF_POINTS = 0;
    public static final int MIN_SHOT = 1;
    public static final int MAX_SHOT = 3;

    private int _home;
    private int _away;

    public BasketScore(int home, int away) {
        if (home >= MIN_POINTS) {
            _home = home;
        } else {
            _home = DEF_POINTS;
        }
        if (away >= MIN_POINTS) {
            _away = away;
        } else {
            _away = DEF_POINTS;
        }
    }

    public int total() {
        return _home + _away;
    }

    public int gap() {
        return Math.abs(_home - _away);
    }

    public BasketScore addHome(int points) {
        if (points >= MIN_SHOT && points <= MAX_SHOT) {
            return new BasketScore(_home + points, _away);
        }
        return new BasketScore(_home, _away);
    }

    public BasketScore addAway(int points) {
        if (points >= MIN_SHOT && points <= MAX_SHOT) {
            return new BasketScore(_home, _away + points);
        }
        return new BasketScore(_home, _away);
    }

    public String toString() {
        return _home + " : " + _away;
    }
}
