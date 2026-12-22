public class Seat {
    private int _row;
    private int _number;
    public static final int MIN_ROW = 1;
    public static final int MAX_ROW = 30;
    public static final int DEF_ROW = 1;

    public Seat(int row, int number) {
        if (validRow(row)) {
            _row = row;
        } else {
            _row = DEF_ROW;
        }
        _number = number;
    }

    /**
     * Returns the seat as a string, such as: row 5 seat 12
     * @return the row and the seat number
     */
    public String toString() {
        return "row " + _row + " seat " + _number;
    }

    public int getRow() {
        return _row;
    }

    public void setRow(int row) {
        if (validRow(row)) {
            _row = row;
        }
    }

    // a helper method: is the row in range
    private boolean validRow(int row) {
        return row >= MIN_ROW && row <= MAX_ROW;
    }
}
