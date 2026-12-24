/**
 * A playing card with a value and a suit.
 * @author Java course
 * @version 1.0
 */
public class Card {
    /** The smallest value of a card */
    public static final int MIN_VALUE = 1;
    /** The largest value of a card, the king */
    public static final int MAX_VALUE = 13;
    /** Default value, used when the value is out of range */
    public static final int DEF_VALUE = 1;
    /** The clubs suit, the lowest one */
    public static final char CLUBS = 'C';
    /** The diamonds suit, higher than CLUBS */
    public static final char DIAMONDS = 'D';
    /** The hearts suit, higher than DIAMONDS */
    public static final char HEARTS = 'H';
    /** The spades suit, the highest one */
    public static final char SPADES = 'S';
    /** Default suit, used when the suit is not one of the four suits */
    public static final char DEF_SUIT = HEARTS;

    private int _value;
    private char _suit;

    /**
     * Constructs a card with the given value and suit.
     * @param value the value, from MIN_VALUE to MAX_VALUE. If out of range, it is set to DEF_VALUE
     * @param suit the suit: CLUBS, DIAMONDS, HEARTS or SPADES.
     * If it is anything else, it is set to DEF_SUIT
     */
    public Card(int value, char suit) {
        if (validValue(value)) {
            _value = value;
        } else {
            _value = DEF_VALUE;
        }
        if (validSuit(suit)) {
            _suit = suit;
        } else {
            _suit = DEF_SUIT;
        }
    }

    /**
     * Constructs a copy of another card.
     * @param other the card to copy
     */
    public Card(Card other) {
        _value = other._value;
        _suit = other._suit;
    }

    /**
     * Returns the card as a string. The three largest values are shown as J, Q and K.
     * @return the value and the letter of the suit, such as: 7 of S or Q of H
     */
    public String toString() {
        String name = "" + _value;
        if (_value == 11) {
            name = "J";
        } else if (_value == 12) {
            name = "Q";
        } else if (_value == 13) {
            name = "K";
        }
        return name + " of " + _suit;
    }

    /**
     * Returns the value.
     * @return the value as a number, also for J, Q and K
     */
    public int getValue() {
        return _value;
    }

    /**
     * Returns the suit.
     * @return CLUBS, DIAMONDS, HEARTS or SPADES
     */
    public char getSuit() {
        return _suit;
    }

    /**
     * Changes the value.
     * @param value the new value, from MIN_VALUE to MAX_VALUE.
     * If out of range, nothing changes
     */
    public void setValue(int value) {
        if (validValue(value)) {
            _value = value;
        }
    }

    /**
     * Changes the suit.
     * @param suit the new suit: CLUBS, DIAMONDS, HEARTS or SPADES.
     * If it is anything else, nothing changes
     */
    public void setSuit(char suit) {
        if (validSuit(suit)) {
            _suit = suit;
        }
    }

    private boolean validValue(int value) {
        if (value >= MIN_VALUE && value <= MAX_VALUE) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validSuit(char suit) {
        if (suit == CLUBS || suit == DIAMONDS || suit == HEARTS || suit == SPADES) {
            return true;
        } else {
            return false;
        }
    }

    /**
     * Checks if this card and another one are the same.
     * @param other the other card
     * @return true if the value and the suit are the same, false otherwise
     */
    public boolean equals(Card other) {
        if (_value == other._value && _suit == other._suit) {
            return true;
        } else {
            return false;
        }
    }

    /**
     * Checks if this card is higher than another one.
     * The values are compared first. If they are the same, the suits are compared,
     * from low to high: CLUBS, DIAMONDS, HEARTS, SPADES.
     * @param other the other card
     * @return true if this card is higher. false if it is lower or if the cards are the same
     */
    public boolean higher(Card other) {
        return _value > other._value || (_value == other._value && _suit > other._suit);
    }

    /**
     * Returns the next card in the same suit. This card does not change.
     * @return a new card with the next value. After MAX_VALUE comes MIN_VALUE
     */
    public Card getNext() {
        return new Card(_value % MAX_VALUE + 1, _suit);
    }

    /**
     * Returns the difference between the values of this card and another one. The suits do not matter.
     * @param other the other card
     * @return the difference between the values, always positive or 0
     */
    public int difference(Card other) {
        return Math.abs(_value - other._value);
    }
}
