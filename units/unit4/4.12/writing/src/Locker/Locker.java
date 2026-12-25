/**
 * A locker in a wall of lockers: its number, its place in the wall and its lock code.
 *
 * @author Course team
 * @version 4.12
 */
public class Locker {
    /** The smallest locker number. */
    public static final int MIN_NUMBER = 1;
    /** The largest locker number. */
    public static final int MAX_NUMBER = 200;
    /** The number of a new locker whose requested number is not valid. */
    public static final int DEF_NUMBER = 100;
    /** The smallest code. */
    public static final int MIN_CODE = 1000;
    /** The largest code. */
    public static final int MAX_CODE = 9999;
    /** The code of a new locker whose requested code is not valid. */
    public static final int DEF_CODE = 1234;

    private int _number;
    private Point _place;
    private int _code;

    /**
     * Creates a locker. A number out of MIN_NUMBER to MAX_NUMBER is replaced by DEF_NUMBER,
     * and a code out of MIN_CODE to MAX_CODE is replaced by DEF_CODE.
     *
     * @param number the locker number
     * @param x the column of the locker in the wall
     * @param y the row of the locker in the wall
     * @param code the lock code
     */
    public Locker(int number, int x, int y, int code) {
        if (number >= MIN_NUMBER && number <= MAX_NUMBER) {
            _number = number;
        } else {
            _number = DEF_NUMBER;
        }
        _place = new Point(x, y);
        if (validCode(code)) {
            _code = code;
        } else {
            _code = DEF_CODE;
        }
    }

    /**
     * Returns the locker number.
     *
     * @return the number
     */
    public int getNumber() {
        return _number;
    }

    /**
     * Returns a copy of the place of the locker in the wall.
     *
     * @return a copy of the place
     */
    public Point getPlace() {
        return new Point(_place);
    }

    /**
     * Returns the lock code.
     *
     * @return the code
     */
    public int getCode() {
        return _code;
    }

    /**
     * Sets a new code. A code out of MIN_CODE to MAX_CODE is ignored.
     *
     * @param code the new code
     */
    public void setCode(int code) {
        if (validCode(code)) {
            _code = code;
        }
    }

    /**
     * Returns the locker as text, for example locker 15 at (3, 1)
     *
     * @return the number and the place
     */
    public String toString() {
        return "locker " + _number + " at " + _place;
    }

    private boolean validCode(int code) {
        return code >= MIN_CODE && code <= MAX_CODE;
    }
}
