public class Ticket {
    public static final double MIN_PRICE = 20.0;
    public static final double DEF_PRICE = 100.0;

    private String _show;
    private Seat _seat;
    private double _price;

    public Ticket(String show, int row, int number, double price) {
        _show = show;
        _seat = new Seat(row, number);
        if (validPrice(price)) {
            _price = price;
        } else {
            _price = DEF_PRICE;
        }
    }

    public Ticket(String show, Seat seat, double price) {
        _show = show;
        _seat = new Seat(seat);
        if (validPrice(price)) {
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

    public void setShow(String show) {
        _show = show;
    }

    public void setSeat(Seat seat) {
        _seat = new Seat(seat);
    }

    public void setPrice(double price) {
        if (validPrice(price)) {
            _price = price;
        }
    }

    private boolean validPrice(double price) {
        return price >= MIN_PRICE;
    }

    public boolean equals(Ticket other) {
        return _show.equals(other._show) && _seat.equals(other._seat) && _price == other._price;
    }

    public boolean before(Ticket other) {
        return _seat.before(other._seat);
    }

    public boolean cheaper(Ticket other) {
        return _price < other._price;
    }

    public boolean isNextTo(Ticket other) {
        return _seat.sameRow(other._seat) && _seat.distance(other._seat) == 1;
    }

    public Ticket upgrade() {
        return new Ticket(_show, _seat.getRow() - 1, _seat.getNumber(), _price);
    }
}
