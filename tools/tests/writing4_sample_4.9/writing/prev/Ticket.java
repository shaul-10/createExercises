public class Ticket {
    public static final int MIN_PRICE = 20;
    public static final int DEF_PRICE = 100;

    private Seat _seat;
    private int _price;

    public Ticket(int row, int number, int price) {
        _seat = new Seat(row, number);
        if (price >= MIN_PRICE) {
            _price = price;
        } else {
            _price = DEF_PRICE;
        }
    }

    public Seat getSeat() {
        return new Seat(_seat);
    }

    public String toString() {
        return _seat + " price " + _price;
    }
}
