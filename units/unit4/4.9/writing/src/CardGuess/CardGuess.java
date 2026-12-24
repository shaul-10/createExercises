public class CardGuess {
    public static final int MIN_POINTS = 1;
    public static final int MAX_POINTS = 10;
    public static final int DEF_POINTS = 5;

    private String _player;
    private Card _card;
    private int _points;

    public CardGuess(String player, int value, char suit, int points) {
        _player = player;
        _card = new Card(value, suit);
        if (validPoints(points)) {
            _points = points;
        } else {
            _points = DEF_POINTS;
        }
    }

    public CardGuess(String player, Card card, int points) {
        this(player, card.getValue(), card.getSuit(), points);
    }

    public String toString() {
        return _player + ": " + _card + " (" + _points + " points)";
    }

    public String getPlayer() {
        return _player;
    }

    public Card getCard() {
        return new Card(_card);
    }

    public int getPoints() {
        return _points;
    }

    public void setCard(Card card) {
        _card = new Card(card);
    }

    public void setPoints(int points) {
        if (validPoints(points)) {
            _points = points;
        }
    }

    private boolean validPoints(int points) {
        return points >= MIN_POINTS && points <= MAX_POINTS;
    }
}
