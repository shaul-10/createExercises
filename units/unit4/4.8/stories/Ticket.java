public class Ticket {
    public static final double MIN_PRICE = 20.0;
    public static final double DEF_PRICE = 100.0;

    private String _show;
    private Seat _seat;
    private double _price;

    public Ticket(String show, int row, int number, double price) {
        _show = show;
        _seat = new Seat(row, number);
        if (price >= MIN_PRICE) {
            _price = price;
        } else {
            _price = DEF_PRICE;
        }
    }

    public String toString() {
        return _show + ": " + _seat + ", price " + _price;
    }

    public String getShow() {
        return _show;
    }

    public Seat getSeat() {
        return new Seat(_seat);
    }

    public double getPrice() {
        return _price;
    }
}
