/**
 * A parking meter that shows how many minutes of parking are left.
 * @author Java course
 * @version 1.0
 */
public class ParkingMeter {
    /** The smallest number of minutes on the meter */
    public static final int MIN_MINUTES = 0;
    /** The largest number of minutes on the meter */
    public static final int MAX_MINUTES = 120;
    /** The parking minutes that one shekel buys */
    public static final int MINUTES_PER_SHEKEL = 10;

    private int _minutes;

    /**
     * Constructs a meter with the given number of minutes.
     * @param minutes the minutes left. If less than MIN_MINUTES, it is set to MIN_MINUTES.
     * If more than MAX_MINUTES, it is set to MAX_MINUTES
     */
    public ParkingMeter(int minutes) {
        if (minutes < MIN_MINUTES) {
            _minutes = MIN_MINUTES;
        } else if (minutes > MAX_MINUTES) {
            _minutes = MAX_MINUTES;
        } else {
            _minutes = minutes;
        }
    }

    /**
     * Returns the minutes left.
     * @return the number of minutes left
     */
    public int getMinutes() {
        return _minutes;
    }

    /**
     * Adds MINUTES_PER_SHEKEL minutes per shekel.
     * The meter never shows more than MAX_MINUTES: the extra minutes are lost.
     * @param shekels the amount paid. If it is not positive, nothing changes
     */
    public void addCoins(int shekels) {
        if (shekels > 0) {
            _minutes = Math.min(_minutes + shekels * MINUTES_PER_SHEKEL, MAX_MINUTES);
        }
    }

    /**
     * Updates the meter after some time has passed.
     * The meter never shows less than MIN_MINUTES.
     * @param minutes the minutes that passed. If it is not positive, nothing changes
     */
    public void pass(int minutes) {
        if (minutes > 0) {
            _minutes = Math.max(_minutes - minutes, MIN_MINUTES);
        }
    }

    /**
     * Checks if the parking time is over.
     * @return true if the meter shows MIN_MINUTES, false otherwise
     */
    public boolean isExpired() {
        return _minutes == MIN_MINUTES;
    }

    /**
     * Returns the time left as a string.
     * @return the minutes and the words "min left", such as: 45 min left
     */
    public String toString() {
        return _minutes + " min left";
    }
}
