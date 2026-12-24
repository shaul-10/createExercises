/**
 * A kite in the sky: its color, its place and its height.
 *
 * @author Course team
 * @version 4.12
 */
public class Kite {
    /** The lowest height of a kite. */
    public static final int MIN_HEIGHT = 10;
    /** The highest height of a kite. */
    public static final int MAX_HEIGHT = 200;
    /** The height of a new kite whose requested height is not valid. */
    public static final int DEF_HEIGHT = 50;

    private String _color;
    private Point _place;
    private int _height;

    /**
     * Creates a kite. A height out of MIN_HEIGHT to MAX_HEIGHT is replaced by DEF_HEIGHT.
     *
     * @param color the color of the kite
     * @param x the x coordinate of the place
     * @param y the y coordinate of the place
     * @param height the height of the kite
     */
    public Kite(String color, int x, int y, int height) {
        _color = color;
        _place = new Point(x, y);
        if (height >= MIN_HEIGHT && height <= MAX_HEIGHT) {
            _height = height;
        } else {
            _height = DEF_HEIGHT;
        }
    }

    /**
     * Returns the color of the kite.
     *
     * @return the color
     */
    public String getColor() {
        return _color;
    }

    /**
     * Returns a copy of the place of the kite.
     *
     * @return a copy of the place
     */
    public Point getPlace() {
        return new Point(_place);
    }

    /**
     * Returns the height of the kite.
     *
     * @return the height
     */
    public int getHeight() {
        return _height;
    }

    /**
     * Sets the height. A height out of MIN_HEIGHT to MAX_HEIGHT is ignored.
     *
     * @param height the new height
     */
    public void setHeight(int height) {
        if (height >= MIN_HEIGHT && height <= MAX_HEIGHT) {
            _height = height;
        }
    }

    /**
     * Checks whether this kite is higher than another kite.
     *
     * @param other the other kite
     * @return true if this kite is higher
     */
    public boolean isHigherThan(Kite other) {
        return _height > other._height;
    }

    /**
     * Returns the kite as text, for example red kite at (20, 30), height 120
     *
     * @return the color, the place and the height
     */
    public String toString() {
        return _color + " kite at " + _place + ", height " + _height;
    }
}
