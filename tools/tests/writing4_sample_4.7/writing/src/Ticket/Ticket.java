public class Ticket {
    private Seat _seat;
    private int _price;

    public Ticket(Seat seat, int price) {
        _seat = seat;
        _price = price;
    }

    public Seat getSeat() {
        return _seat;
    }

    public int getPrice() {
        return _price;
    }

    public String toString() {
        return _seat.toString() + " price " + _price;
    }
}
