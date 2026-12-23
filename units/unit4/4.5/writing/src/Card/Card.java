public class Card {
    public static final int MIN_VALUE = 1;
    public static final int MAX_VALUE = 13;
    public static final int DEF_VALUE = 1;
    public static final char CLUBS = 'C';
    public static final char DIAMONDS = 'D';
    public static final char HEARTS = 'H';
    public static final char SPADES = 'S';
    public static final char DEF_SUIT = HEARTS;

    private int _value;
    private char _suit;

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

    public int getValue() {
        return _value;
    }

    public char getSuit() {
        return _suit;
    }

    public void setValue(int value) {
        if (validValue(value)) {
            _value = value;
        }
    }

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

    public boolean equals(Card other) {
        if (_value == other._value && _suit == other._suit) {
            return true;
        } else {
            return false;
        }
    }

    public boolean higher(Card other) {
        return _value > other._value || (_value == other._value && _suit > other._suit);
    }

    public Card getNext() {
        return new Card(_value % MAX_VALUE + 1, _suit);
    }

    public int difference(Card other) {
        return Math.abs(_value - other._value);
    }
}
