public class QuizResult {
    public static final int MIN_POINTS = 0;
    public static final int MAX_POINTS = 100;
    public static final int DEF_POINTS = 0;

    private String _name;
    private int _points;

    public QuizResult(String name, int points) {
        _name = name;
        if (points >= MIN_POINTS && points <= MAX_POINTS) {
            _points = points;
        } else {
            _points = DEF_POINTS;
        }
    }

    public int getPoints() {
        return _points;
    }

    public boolean beats(QuizResult other) {
        return _points > other._points;
    }

    public boolean tied(QuizResult other) {
        return _points == other._points;
    }
}
