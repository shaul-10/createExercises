public class Frame {
    private Seat _corner;
    private int _size;

    public Frame(int row, int number, int size) {
        _corner = new Seat(row, number);
        _size = size;
    }

    public Frame(Seat corner, int size) {
        _corner = corner;
        _size = size;
    }

    public String toString() {
        return _corner + " size " + _size;
    }
}
