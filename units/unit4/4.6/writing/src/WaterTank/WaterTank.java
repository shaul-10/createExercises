/**
 * A water tank with a capacity and the amount of water in it, in whole liters.
 * @author Java course
 * @version 1.0
 */
public class WaterTank {
    /** The smallest capacity of a tank, in liters */
    public static final int MIN_CAPACITY = 1;
    /** Default capacity, in liters */
    public static final int DEF_CAPACITY = 100;
    /** The smallest amount of water in a tank, in liters */
    public static final int MIN_LITERS = 0;

    private int _capacity;
    private int _liters;

    /**
     * Constructs a tank with the given capacity and amount of water.
     * @param capacity the capacity in liters. If less than MIN_CAPACITY, it is set to DEF_CAPACITY
     * @param liters the liters in the tank, from MIN_LITERS to the capacity of the tank.
     * If out of range, it is set to MIN_LITERS
     */
    public WaterTank(int capacity, int liters) {
        if (capacity >= MIN_CAPACITY) {
            _capacity = capacity;
        } else {
            _capacity = DEF_CAPACITY;
        }
        if (liters >= MIN_LITERS && liters <= _capacity) {
            _liters = liters;
        } else {
            _liters = MIN_LITERS;
        }
    }

    /**
     * Adds water to the tank, until it is full.
     * @param liters the liters to add. If it is not positive, nothing changes
     * @return the liters that did not fit in the tank, or 0 if all the water fit
     * or nothing changed
     */
    public int fill(int liters) {
        if (liters <= 0) {
            return 0;
        }
        int added = Math.min(liters, _capacity - _liters);
        _liters = _liters + added;
        return liters - added;
    }

    /**
     * Pours water out of the tank, until it is empty.
     * @param liters the liters to pour out. If it is not positive, nothing changes
     * @return the liters that were really poured out, or 0 if nothing changed
     */
    public int pour(int liters) {
        if (liters <= 0) {
            return 0;
        }
        int poured = Math.min(liters, _liters);
        _liters = _liters - poured;
        return poured;
    }

    /**
     * Pours water from this tank into another tank,
     * until this tank is empty or the other tank is full.
     * @param other the tank that gets the water
     * @return the liters that moved from this tank to the other tank
     */
    public int pourInto(WaterTank other) {
        int moved = pour(other._capacity - other._liters);
        other.fill(moved);
        return moved;
    }

    /**
     * Returns the amount of water and the capacity as a string.
     * @return the liters in the tank and the capacity, such as: 80/100 liters
     */
    public String toString() {
        return _liters + "/" + _capacity + " liters";
    }
}
