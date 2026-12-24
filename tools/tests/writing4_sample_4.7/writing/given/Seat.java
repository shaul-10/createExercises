public class Seat {
    private int _row;
    private int _number;

    public Seat(int row, int number) {
        _row = row;
        _number = number;
    }

    public int getRow() {
        return _row;
    }

    public int getNumber() {
        return _number;
    }

    public String toString() {
        return "row " + _row + " seat " + _number;
    }
}
