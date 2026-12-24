public class Ticket {
    public static final int MIN_PRICE = 20;
    public static final int DEF_PRICE = 100;

    private Seat _seat;
    private int _price;

    public Ticket(int row, int number, int price) {
        _seat = new Seat(row, number);
        if (validPrice(price)) {
            _price = price;
        } else {
            _price = DEF_PRICE;
        }
    }

    public Ticket(Seat seat, int price) {
        this(seat.getRow(), seat.getNumber(), price);
    }

    public Seat getSeat() {
        return new Seat(_seat);
    }

    public String toString() {
        return _seat + " price " + _price;
    }

    public void setSeat(Seat seat) {
        _seat = new Seat(seat);
    }

    public void setPrice(int price) {
        if (validPrice(price)) {
            _price = price;
        }
    }

    private boolean validPrice(int price) {
        return price >= MIN_PRICE;
    }
}
