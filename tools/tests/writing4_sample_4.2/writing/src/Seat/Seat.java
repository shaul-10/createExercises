public class Seat {
    public static final int MIN_ROW = 1;
    public static final int MAX_ROW = 30;
    public static final int DEF_ROW = 1;
    private int _row;
    private int _number;

    public Seat(int row, int number) {
        if (row >= MIN_ROW && row <= MAX_ROW) {
            _row = row;
        } else {
            _row = DEF_ROW;
        }
        _number = number;
    }

    public String toString() {
        return "row " + _row + " seat " + _number;
    }

    public int getRow() {
        return _row;
    }

    public void setRow(int row) {
        if (row >= MIN_ROW && row <= MAX_ROW) {
            _row = row;
        }
    }
}
