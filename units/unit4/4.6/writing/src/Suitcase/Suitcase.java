/**
 * A suitcase that a passenger takes on a plane.
 * Up to FREE_WEIGHT there is no fee, and above it the passenger pays by weight.
 * @author Java course
 * @version 1.0
 */
public class Suitcase {
    /** The smallest weight of a suitcase, in kg */
    public static final int MIN_WEIGHT = 1;
    /** The largest weight of a suitcase, in kg */
    public static final int MAX_WEIGHT = 32;
    /** Default weight, in kg */
    public static final int DEF_WEIGHT = 10;
    /** The largest weight without a fee, in kg */
    public static final int FREE_WEIGHT = 23;
    /** The fee in shekels per kg above FREE_WEIGHT */
    public static final int FEE_PER_KG = 40;

    private String _owner;
    private int _weight;

    /**
     * Constructs a suitcase with the given owner and weight.
     * @param owner the name of the owner
     * @param weight the weight in kg, from MIN_WEIGHT to MAX_WEIGHT.
     * If out of range, it is set to DEF_WEIGHT
     */
    public Suitcase(String owner, int weight) {
        _owner = owner;
        if (weight >= MIN_WEIGHT && weight <= MAX_WEIGHT) {
            _weight = weight;
        } else {
            _weight = DEF_WEIGHT;
        }
    }

    /**
     * Returns the weight.
     * @return the weight in kg
     */
    public int getWeight() {
        return _weight;
    }

    /**
     * Returns the fee that the passenger pays.
     * @return FEE_PER_KG shekels per kg above FREE_WEIGHT, or 0 if the weight is not above FREE_WEIGHT
     */
    public int getFee() {
        if (_weight > FREE_WEIGHT) {
            return (_weight - FREE_WEIGHT) * FEE_PER_KG;
        }
        return 0;
    }

    /**
     * Adds weight to the suitcase, only if the new weight is not more than MAX_WEIGHT.
     * @param kg the weight to add, in kg. It must be positive
     * @return true if the weight was added.
     * false if kg is not positive or the suitcase would be too heavy, and then nothing changes
     */
    public boolean pack(int kg) {
        if (kg > 0 && _weight + kg <= MAX_WEIGHT) {
            _weight = _weight + kg;
            return true;
        }
        return false;
    }

    /**
     * Returns the owner and the weight as a string.
     * @return the owner and the weight, such as: Dana: 21 kg
     */
    public String toString() {
        return _owner + ": " + _weight + " kg";
    }
}
