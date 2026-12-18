public class Card {
    private int _value;
    private char _suit;

    public Card(int value, char suit) {
        _value = value;
        _suit = suit;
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
}
