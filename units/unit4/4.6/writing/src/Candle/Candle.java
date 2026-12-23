/**
 * A candle that gets shorter as it burns.
 * @author Java course
 * @version 1.0
 */
public class Candle {
    /** The smallest height of a new candle, in cm */
    public static final int MIN_HEIGHT = 1;
    /** The largest height of a new candle, in cm */
    public static final int MAX_HEIGHT = 30;
    /** Default height, in cm */
    public static final int DEF_HEIGHT = 10;
    /** The height that burns in one hour, in cm */
    public static final int CM_PER_HOUR = 2;

    private int _height;

    /**
     * Constructs a new candle with the given height.
     * @param height the height in cm, from MIN_HEIGHT to MAX_HEIGHT.
     * If out of range, it is set to DEF_HEIGHT
     */
    public Candle(int height) {
        if (height >= MIN_HEIGHT && height <= MAX_HEIGHT) {
            _height = height;
        } else {
            _height = DEF_HEIGHT;
        }
    }

    /**
     * Returns how long the candle can still burn.
     * @return the number of full hours left. A part of an hour is not counted
     */
    public int hoursLeft() {
        return _height / CM_PER_HOUR;
    }

    /**
     * Burns the candle for one hour.
     * The candle gets shorter by CM_PER_HOUR, but its height is never less than 0.
     */
    public void burn() {
        burn(1);
    }

    /**
     * Burns the candle for the given number of hours.
     * The candle gets shorter by CM_PER_HOUR every hour, but its height is never less than 0.
     * @param hours the number of hours. If it is not positive, nothing changes
     */
    public void burn(int hours) {
        if (hours > 0) {
            _height = Math.max(_height - hours * CM_PER_HOUR, 0);
        }
    }

    /**
     * Returns the height as a string.
     * @return the height and the unit, such as: 12 cm
     */
    public String toString() {
        return _height + " cm";
    }
}
