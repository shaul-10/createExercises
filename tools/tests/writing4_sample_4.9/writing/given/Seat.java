public class Seat {
    private int _row;
    private int _number;

    public Seat(int row, int number) {
        _row = row;
        _number = number;
    }

    public Seat(Seat other) {
        _row = other._row;
        _number = other._number;
    }

    public int getRow() {
        return _row;
    }

    public int getNumber() {
        return _number;
    }

    public void setRow(int row) {
        _row = row;
    }

    public String toString() {
        return "row " + _row + " seat " + _number;
    }
}
