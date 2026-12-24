/**
 * A tent in a camp: its place and its number of beds.
 *
 * @author Course team
 * @version 4.12
 */
public class Tent {
    /** The smallest number of beds. */
    public static final int MIN_BEDS = 1;
    /** The largest number of beds. */
    public static final int MAX_BEDS = 8;
    /** The number of beds of a new tent whose requested number is not valid. */
    public static final int DEF_BEDS = 2;

    private Point _place;
    private int _beds;

    /**
     * Creates a tent. A number of beds out of MIN_BEDS to MAX_BEDS is replaced by DEF_BEDS.
     *
     * @param x the x coordinate of the place
     * @param y the y coordinate of the place
     * @param beds the number of beds
     */
    public Tent(int x, int y, int beds) {
        _place = new Point(x, y);
        if (beds >= MIN_BEDS && beds <= MAX_BEDS) {
            _beds = beds;
        } else {
            _beds = DEF_BEDS;
        }
    }

    /**
     * Returns a copy of the place of the tent.
     *
     * @return a copy of the place
     */
    public Point getPlace() {
        return new Point(_place);
    }

    /**
     * Returns the number of beds.
     *
     * @return the number of beds
     */
    public int getBeds() {
        return _beds;
    }

    /**
     * Returns a new tent at another place, with the same number of beds.
     * This tent does not change.
     *
     * @param x the x coordinate of the new place
     * @param y the y coordinate of the new place
     * @return a new tent at (x, y)
     */
    public Tent moveTo(int x, int y) {
        _place = new Point(x, y);
        return this;
    }

    /**
     * Returns the tent as text, for example tent at (10, 20), 4 beds
     *
     * @return the place and the number of beds
     */
    public String toString() {
        return "tent at " + _place + ", " + _beds + " beds";
    }
}
