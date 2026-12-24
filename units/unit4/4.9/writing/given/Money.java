/**
 * An amount of money in shekels and agorot.
 * @author Java course
 * @version 1.0
 */
public class Money {
    /** The smallest number of shekels in an amount */
    public static final int MIN_SHEKELS = 0;
    /** Default shekels, used when the shekels are not valid */
    public static final int DEF_SHEKELS = 0;
    /** The smallest number of agorot in an amount */
    public static final int MIN_AGOROT = 0;
    /** The largest number of agorot in an amount, before they become a full shekel */
    public static final int MAX_AGOROT = 99;
    /** Default agorot, used when the agorot are out of range */
    public static final int DEF_AGOROT = 0;
    /** The number of agorot in one shekel */
    public static final int AGOROT_PER_SHEKEL = 100;

    private int _shekels;
    private int _agorot;

    /**
     * Constructs an amount with the given shekels and agorot.
     * @param shekels the shekels. If less than MIN_SHEKELS, it is set to DEF_SHEKELS
     * @param agorot the agorot, from MIN_AGOROT to MAX_AGOROT. If out of range, it is set to DEF_AGOROT
     */
    public Money(int shekels, int agorot) {
        if (validShekels(shekels)) {
            _shekels = shekels;
        } else {
            _shekels = DEF_SHEKELS;
        }
        if (validAgorot(agorot)) {
            _agorot = agorot;
        } else {
            _agorot = DEF_AGOROT;
        }
    }

    /**
     * Constructs a copy of another amount of money.
     * @param other the amount of money to copy
     */
    public Money(Money other) {
        _shekels = other._shekels;
        _agorot = other._agorot;
    }

    /**
     * Returns the amount as a string.
     * @return the shekels, a point and two digits of agorot, such as: 12.05
     */
    public String toString() {
        String agorot = "" + _agorot;
        if (_agorot < 10) {
            agorot = "0" + agorot;
        }
        return _shekels + "." + agorot;
    }

    /**
     * Returns the shekels.
     * @return the shekels of the amount, without the agorot
     */
    public int getShekels() {
        return _shekels;
    }

    /**
     * Returns the agorot.
     * @return the agorot of the amount, without the shekels
     */
    public int getAgorot() {
        return _agorot;
    }

    /**
     * Changes the shekels.
     * @param shekels the new shekels.
     * If less than MIN_SHEKELS, nothing changes
     */
    public void setShekels(int shekels) {
        if (validShekels(shekels)) {
            _shekels = shekels;
        }
    }

    /**
     * Changes the agorot.
     * @param agorot the new agorot, from MIN_AGOROT to MAX_AGOROT.
     * If out of range, nothing changes
     */
    public void setAgorot(int agorot) {
        if (validAgorot(agorot)) {
            _agorot = agorot;
        }
    }

    private boolean validShekels(int shekels) {
        if (shekels >= MIN_SHEKELS) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validAgorot(int agorot) {
        if (agorot >= MIN_AGOROT && agorot <= MAX_AGOROT) {
            return true;
        } else {
            return false;
        }
    }

    /**
     * Checks if this amount and another one are the same.
     * @param other the other amount
     * @return true if the shekels and the agorot are the same, false otherwise
     */
    public boolean equals(Money other) {
        if (_shekels == other._shekels && _agorot == other._agorot) {
            return true;
        } else {
            return false;
        }
    }

    /**
     * Checks if this amount is smaller than another one.
     * @param other the other amount
     * @return true if this amount is smaller. false if it is larger or if the amounts are the same
     */
    public boolean cheaper(Money other) {
        return _shekels < other._shekels || (_shekels == other._shekels && _agorot < other._agorot);
    }

    /**
     * Checks if this amount is larger than another one.
     * @param other the other amount
     * @return true if this amount is larger. false if it is smaller or if the amounts are the same
     */
    public boolean moreExpensive(Money other) {
        return other.cheaper(this);
    }

    /**
     * Adds another amount to this one. This amount does not change.
     * @param other the amount to add
     * @return a new amount, the sum of the two amounts
     */
    public Money add(Money other) {
        return add(other._shekels, other._agorot);
    }

    /**
     * Adds shekels and agorot to this amount. This amount does not change.
     * It is assumed that the two parameters are not negative.
     * @param shekels the shekels to add
     * @param agorot the agorot to add. It can be more than MAX_AGOROT
     * @return a new amount, the sum
     */
    public Money add(int shekels, int agorot) {
        int total = _shekels * AGOROT_PER_SHEKEL + _agorot + shekels * AGOROT_PER_SHEKEL + agorot;
        return new Money(total / AGOROT_PER_SHEKEL, total % AGOROT_PER_SHEKEL);
    }

    /**
     * Multiplies this amount. This amount does not change.
     * @param n how many times to take the amount. It is assumed that it is not negative
     * @return a new amount, n times this amount
     */
    public Money times(int n) {
        int total = (_shekels * AGOROT_PER_SHEKEL + _agorot) * n;
        return new Money(total / AGOROT_PER_SHEKEL, total % AGOROT_PER_SHEKEL);
    }

    /**
     * Returns the difference between this amount and another one.
     * @param other the other amount
     * @return the difference in agorot (not in shekels), always positive or 0
     */
    public int difference(Money other) {
        return Math.abs(_shekels * AGOROT_PER_SHEKEL + _agorot - (other._shekels * AGOROT_PER_SHEKEL + other._agorot));
    }
}
