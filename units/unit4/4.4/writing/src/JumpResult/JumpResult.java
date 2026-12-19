public class JumpResult {
    public static final int MIN_HEIGHT = 100;
    public static final int MAX_HEIGHT = 250;
    public static final int DEF_HEIGHT = 150;
    public static final int MIN_ATTEMPTS = 1;
    public static final int MAX_ATTEMPTS = 3;
    public static final int DEF_ATTEMPTS = 3;

    private String _name;
    private int _height;
    private int _attempts;

    public JumpResult(String name, int height, int attempts) {
        _name = name;
        if (height >= MIN_HEIGHT && height <= MAX_HEIGHT) {
            _height = height;
        } else {
            _height = DEF_HEIGHT;
        }
        if (attempts >= MIN_ATTEMPTS && attempts <= MAX_ATTEMPTS) {
            _attempts = attempts;
        } else {
            _attempts = DEF_ATTEMPTS;
        }
    }

    public int getHeight() {
        return _height;
    }

    public int getAttempts() {
        return _attempts;
    }

    public boolean equals(JumpResult other) {
        return _height == other._height && _attempts == other._attempts;
    }

    public boolean better(JumpResult other) {
        return _height > other._height || (_height == other._height && _attempts < other._attempts);
    }

    public boolean worse(JumpResult other) {
        return !better(other) && !equals(other);
    }
}
