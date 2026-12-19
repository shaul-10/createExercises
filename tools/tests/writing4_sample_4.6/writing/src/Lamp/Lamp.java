/**
 * A lamp with a brightness level.
 * @author Java course
 * @version 4.6
 */
public class Lamp {
    /** The highest brightness level. */
    public static final int MAX_LEVEL = 10;

    private int _level;

    /**
     * Creates a lamp. A level out of the range 0 to MAX_LEVEL is kept as 0.
     * @param level the brightness level
     */
    public Lamp(int level) {
        if (level >= 0 && level <= MAX_LEVEL) {
            _level = level;
        } else {
            _level = 0;
        }
    }

    /**
     * Returns the brightness level.
     * @return the brightness level
     */
    public int getLevel() {
        return _level;
    }
}
