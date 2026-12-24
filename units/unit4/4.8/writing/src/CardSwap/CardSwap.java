public class CardSwap {
    private String _player;
    private Card _given;
    private Card _taken;

    public CardSwap(String player, int givenValue, char givenSuit, int takenValue, char takenSuit) {
        _player = player;
        _given = new Card(givenValue, givenSuit);
        _taken = new Card(takenValue, takenSuit);
    }

    public String toString() {
        return _player + ": " + _given + " for " + _taken;
    }

    public String getPlayer() {
        return _player;
    }

    public Card getGiven() {
        return new Card(_given);
    }

    public Card getTaken() {
        return new Card(_taken);
    }
}
