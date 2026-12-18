public class Seat {
    public static final int MAX_ROW = 30;
    private int _row;
    private int _number;

    public Seat(int row, int number) {
        _row = row;
        _number = number;
    }

    public String toString() {
        return "row " + _row + " seat " + _number;
    }

    public int getRow() {
        return _row;
    }

    public void setRow(int row) {
        if (row >= 1 && row <= MAX_ROW) {
            _row = row;
        }
    }
}
