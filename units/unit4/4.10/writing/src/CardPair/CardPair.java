public class CardPair {
    private String _player;
    private Card _first;
    private Card _second;

    public CardPair(String player, int value1, char suit1, int value2, char suit2) {
        _player = player;
        _first = new Card(value1, suit1);
        _second = new Card(value2, suit2);
    }

    public String toString() {
        return _player + ": " + _first + ", " + _second;
    }

    public boolean equals(CardPair other) {
        return _player.equals(other._player) && _first.equals(other._first) && _second.equals(other._second);
    }

    public boolean sameCards(CardPair other) {
        boolean sameOrder = _first.equals(other._first) && _second.equals(other._second);
        boolean swapped = _first.equals(other._second) && _second.equals(other._first);
        return sameOrder || swapped;
    }
}
