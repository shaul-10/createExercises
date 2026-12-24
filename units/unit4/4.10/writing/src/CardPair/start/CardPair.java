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
}
