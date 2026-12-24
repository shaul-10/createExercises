/**
 * A point on a board, with whole x and y coordinates.
 * x grows to the right and y grows up.
 * @author Java course
 * @version 1.0
 */
public class Point {
    /** The smallest coordinate, for x and for y */
    public static final int MIN_COORD = 0;
    /** The largest coordinate, for x and for y */
    public static final int MAX_COORD = 100;
    /** Default coordinate, used when x or y is out of range */
    public static final int DEF_COORD = 0;

    private int _x;
    private int _y;

    /**
     * Constructs a point with the given coordinates.
     * @param x the x coordinate, from MIN_COORD to MAX_COORD. If out of range, it is set to DEF_COORD
     * @param y the y coordinate, from MIN_COORD to MAX_COORD. If out of range, it is set to DEF_COORD
     */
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

    /**
     * Constructs a copy of another point.
     * @param other the point to copy
     */
    public Point(Point other) {
        _x = other._x;
        _y = other._y;
    }

    /**
     * Returns the point as a string.
     * @return the two coordinates in parentheses, such as: (3, 7)
     */
    public String toString() {
        return "(" + _x + ", " + _y + ")";
    }

    /**
     * Returns the x coordinate.
     * @return the x coordinate
     */
    public int getX() {
        return _x;
    }

    /**
     * Returns the y coordinate.
     * @return the y coordinate
     */
    public int getY() {
        return _y;
    }

    /**
     * Changes the x coordinate.
     * @param x the new x coordinate, from MIN_COORD to MAX_COORD.
     * If out of range, nothing changes
     */
    public void setX(int x) {
        if (validCoord(x)) {
            _x = x;
        }
    }

    /**
     * Changes the y coordinate.
     * @param y the new y coordinate, from MIN_COORD to MAX_COORD.
     * If out of range, nothing changes
     */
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

    /**
     * Checks if this point and another one are the same.
     * @param other the other point
     * @return true if both coordinates are the same, false otherwise
     */
    public boolean equals(Point other) {
        if (_x == other._x && _y == other._y) {
            return true;
        } else {
            return false;
        }
    }

    /**
     * Checks if this point is to the left of another one. The y coordinates do not matter.
     * @param other the other point
     * @return true if the x of this point is smaller, false otherwise
     */
    public boolean isLeftOf(Point other) {
        return _x < other._x;
    }

    /**
     * Checks if this point is above another one. The x coordinates do not matter.
     * @param other the other point
     * @return true if the y of this point is larger, false otherwise, also at the same height
     */
    public boolean isAbove(Point other) {
        return _y > other._y;
    }

    /**
     * Checks if this point is closer to (0, 0) than another one.
     * The distance is counted in steps along the axes: x + y.
     * @param other the other point
     * @return true if this point is closer, false otherwise, also at the same distance
     */
    public boolean closerToOrigin(Point other) {
        return _x + _y < other._x + other._y;
    }

    /**
     * Returns the point to the right of this one. This point does not change.
     * @param steps the steps to the right. A negative number moves to the left
     * @return a new point. If the new x is out of range, it is set to DEF_COORD
     */
    public Point moveRight(int steps) {
        return new Point(_x + steps, _y);
    }

    /**
     * Returns the point above this one. This point does not change.
     * @param steps the steps up. A negative number moves down
     * @return a new point. If the new y is out of range, it is set to DEF_COORD
     */
    public Point moveUp(int steps) {
        return new Point(_x, _y + steps);
    }

    /**
     * Returns the point after a move in both directions. This point does not change.
     * @param dx the steps to the right. A negative number moves to the left
     * @param dy the steps up. A negative number moves down
     * @return a new point. A new coordinate that is out of range is set to DEF_COORD
     */
    public Point move(int dx, int dy) {
        return new Point(_x + dx, _y + dy);
    }

    /**
     * Returns the distance between this point and another one.
     * @param other the other point
     * @return the steps left or right plus the steps up or down, not in a straight line.
     * Always positive or 0
     */
    public int distance(Point other) {
        return Math.abs(_x - other._x) + Math.abs(_y - other._y);
    }
}
