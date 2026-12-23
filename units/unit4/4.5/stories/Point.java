public class Point {
    public static final int MIN_COORD = 0;
    public static final int MAX_COORD = 100;
    public static final int DEF_COORD = 0;

    private int _x;
    private int _y;

    public Point(int x, int y) {
        if (validCoord(x)) {
            _x = x;
        } else {
            _x = DEF_COORD;
        }
        if (validCoord(y)) {
            _y = y;
        } else {
            _y = DEF_COORD;
        }
    }

    public String toString() {
        return "(" + _x + ", " + _y + ")";
    }

    public int getX() {
        return _x;
    }

    public int getY() {
        return _y;
    }

    public void setX(int x) {
        if (validCoord(x)) {
            _x = x;
        }
    }

    public void setY(int y) {
        if (validCoord(y)) {
            _y = y;
        }
    }

    private boolean validCoord(int coord) {
        if (coord >= MIN_COORD && coord <= MAX_COORD) {
            return true;
        } else {
            return false;
        }
    }

    public boolean equals(Point other) {
        if (_x == other._x && _y == other._y) {
            return true;
        } else {
            return false;
        }
    }

    public boolean isLeftOf(Point other) {
        return _x < other._x;
    }

    public boolean isAbove(Point other) {
        return _y > other._y;
    }

    public boolean closerToOrigin(Point other) {
        return _x + _y < other._x + other._y;
    }

    public Point moveRight(int steps) {
        return new Point(_x + steps, _y);
    }

    public Point moveUp(int steps) {
        return new Point(_x, _y + steps);
    }

    public Point move(int dx, int dy) {
        return new Point(_x + dx, _y + dy);
    }

    public int distance(Point other) {
        return Math.abs(_x - other._x) + Math.abs(_y - other._y);
    }
}
