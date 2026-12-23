/**
 * A bus card that holds money and pays for rides.
 * @author Java course
 * @version 1.0
 */
public class BusCard {
    /** The smallest balance on a card, in shekels */
    public static final int MIN_BALANCE = 0;
    /** The largest balance on a card, in shekels */
    public static final int MAX_BALANCE = 200;
    /** Default balance, in shekels */
    public static final int DEF_BALANCE = 0;
    /** The price of one ride, in shekels */
    public static final int RIDE_PRICE = 8;

    private int _balance;

    /**
     * Constructs a card with the given balance.
     * @param balance the balance in shekels, from MIN_BALANCE to MAX_BALANCE.
     * If out of range, it is set to DEF_BALANCE
     */
    public BusCard(int balance) {
        if (balance >= MIN_BALANCE && balance <= MAX_BALANCE) {
            _balance = balance;
        } else {
            _balance = DEF_BALANCE;
        }
    }

    /**
     * Returns how many rides the card can still pay for.
     * @return the number of full rides that the balance is enough for
     */
    public int ridesLeft() {
        return _balance / RIDE_PRICE;
    }

    /**
     * Pays RIDE_PRICE for one ride, only if the balance is enough.
     * @return true if the ride was paid.
     * false if the balance is less than RIDE_PRICE, and then nothing changes
     */
    public boolean ride() {
        if (_balance >= RIDE_PRICE) {
            _balance = _balance - RIDE_PRICE;
            return true;
        }
        return false;
    }

    /**
     * Adds money to the card.
     * @param shekels the amount to add. If it is not positive, or if the new balance would be
     * more than MAX_BALANCE, nothing changes
     */
    public void load(int shekels) {
        if (shekels > 0 && _balance + shekels <= MAX_BALANCE) {
            _balance = _balance + shekels;
        }
    }

    /**
     * Returns the balance as a string.
     * @return the balance and the word "shekels", such as: 20 shekels
     */
    public String toString() {
        return _balance + " shekels";
    }
}
