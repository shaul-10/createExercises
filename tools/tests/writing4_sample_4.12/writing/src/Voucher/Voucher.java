/**
 * A gift voucher of a shop: an amount of money that can be used until an expiry date.
 *
 * @author Course team
 * @version 4.12
 */
public class Voucher {
    /** The smallest amount, in shekels, of a new voucher. */
    public static final int MIN_SHEKELS = 10;
    /** The amount, in shekels, of a new voucher whose requested amount is too small. */
    public static final int DEF_SHEKELS = 100;

    private String _shop;
    private Money _amount;
    private CalDate _expiry;

    /**
     * Creates a voucher. The voucher keeps copies of the amount and of the date,
     * so a later change of the given objects does not change the voucher.
     * An amount of less than MIN_SHEKELS shekels is replaced by DEF_SHEKELS shekels.
     *
     * @param shop the name of the shop
     * @param amount the amount of the voucher
     * @param expiry the last day on which the voucher can be used
     */
    public Voucher(String shop, Money amount, CalDate expiry) {
        _shop = shop;
        if (validAmount(amount)) {
            _amount = new Money(amount);
        } else {
            _amount = new Money(DEF_SHEKELS, 0);
        }
        _expiry = new CalDate(expiry);
    }

    /**
     * Returns the name of the shop.
     *
     * @return the name of the shop
     */
    public String getShop() {
        return _shop;
    }

    /**
     * Returns a copy of the amount left on the voucher.
     *
     * @return a copy of the amount
     */
    public Money getAmount() {
        return new Money(_amount);
    }

    /**
     * Returns a copy of the expiry date.
     *
     * @return a copy of the last day on which the voucher can be used
     */
    public CalDate getExpiry() {
        return new CalDate(_expiry);
    }

    /**
     * Sets a new expiry date. The voucher keeps a copy of the date.
     *
     * @param expiry the new last day on which the voucher can be used
     */
    public void setExpiry(CalDate expiry) {
        _expiry = new CalDate(expiry);
    }

    /**
     * Checks whether the voucher can be used on a given day: up to the expiry date,
     * including the expiry date itself.
     *
     * @param day the day to check
     * @return true if day is not after the expiry date
     */
    public boolean isValidOn(CalDate day) {
        return !day.after(_expiry);
    }

    /**
     * Pays a price with the voucher. If the amount left is at least the price,
     * the price is taken off the amount. Otherwise the amount does not change.
     *
     * @param price the price to pay
     * @return true if the price was paid
     */
    public boolean use(Money price) {
        if (price.moreExpensive(_amount)) {
            return false;
        }
        int left = _amount.difference(price);
        _amount = new Money(left / Money.AGOROT_PER_SHEKEL, left % Money.AGOROT_PER_SHEKEL);
        return true;
    }

    /**
     * Returns the voucher as text, for example Books4U: 150.00 until 30/12/2027
     *
     * @return the shop, the amount and the expiry date
     */
    public String toString() {
        return _shop + ": " + _amount + " until " + _expiry;
    }

    private boolean validAmount(Money amount) {
        return amount.getShekels() >= MIN_SHEKELS;
    }
}
