/**
 * A hike with a distance in km and a climb in meters.
 * The object never changes after it is constructed.
 * @author Java course
 * @version 1.0
 */
public class Hike {
    /** The smallest distance of a hike, in km */
    public static final int MIN_KM = 1;
    /** Default distance, in km */
    public static final int DEF_KM = 5;
    /** The smallest climb of a hike, in meters */
    public static final int MIN_CLIMB = 0;
    /** The walking time of one km, in minutes */
    public static final int MINUTES_PER_KM = 15;
    /** The climb in meters that adds one minute to the hike */
    public static final int METERS_PER_MINUTE = 10;

    private int _km;
    private int _climb;

    /**
     * Constructs a hike with the given distance and climb.
     * @param km the distance in km. If less than MIN_KM, it is set to DEF_KM
     * @param climb the climb in meters. If less than MIN_CLIMB, it is set to MIN_CLIMB
     */
    public Hike(int km, int climb) {
        if (km >= MIN_KM) {
            _km = km;
        } else {
            _km = DEF_KM;
        }
        if (climb >= MIN_CLIMB) {
            _climb = climb;
        } else {
            _climb = MIN_CLIMB;
        }
    }

    /**
     * Returns the time that the hike takes: MINUTES_PER_KM for every km,
     * and one more minute for every full METERS_PER_MINUTE of climb.
     * @return the time in whole minutes
     */
    public int duration() {
        return _km * MINUTES_PER_KM + _climb / METERS_PER_MINUTE;
    }

    /**
     * Checks if this hike is harder than another one. The harder hike is the one that takes more time.
     * @param other the other hike
     * @return true if this hike takes more time than the other one.
     * false if it takes less time or the same time
     */
    public boolean harder(Hike other) {
        return duration() > other.duration();
    }

    /**
     * Returns a longer hike with the same climb. This hike does not change.
     * @param km the km to add. If it is not positive, no km are added
     * @return a new hike with the new distance, or a new hike with the same distance
     * if no km were added
     */
    public Hike extend(int km) {
        if (km > 0) {
            return new Hike(_km + km, _climb);
        }
        return new Hike(_km, _climb);
    }

    /**
     * Returns the distance and the climb as a string.
     * @return the distance and the climb, such as: 8 km, climb 300 m
     */
    public String toString() {
        return _km + " km, climb " + _climb + " m";
    }
}
