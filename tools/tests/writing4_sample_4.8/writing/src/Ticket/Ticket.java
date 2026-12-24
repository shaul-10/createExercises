public class Ticket {
    private Seat _seat;
    private int _price;

    public Ticket(int row, int number, int price) {
        _seat = new Seat(row, number);
        _price = price;
    }

    public String toString() {
        return _seat + " price " + _price;
    }

    public Seat getSeat() {
        return new Seat(_seat);
    }

    public int getPrice() {
        return _price;
    }
}
