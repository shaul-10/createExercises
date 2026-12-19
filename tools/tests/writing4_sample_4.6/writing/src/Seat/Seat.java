/**
 * A seat in a theatre hall: a row and a seat number in the row.
 * @author Java course
 * @version 4.6
 */
public class Seat {
    private int _row;
    private int _number;
    /** The first row. */
    public static final int MIN_ROW = 1;
    /** The last row. */
    public static final int MAX_ROW = 30;
    /** The row of a seat created with a row out of range. */
    public static final int DEF_ROW = 1;

    /**
     * Creates a seat. A row out of the range MIN_ROW to MAX_ROW is kept as DEF_ROW.
     * @param row the row
     * @param number the seat number in the row
     */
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

    /**
     * Returns the row.
     * @return the row
     */
    public int getRow() {
        return _row;
    }

    /**
     * Changes the row, only when the new row is in the range MIN_ROW to MAX_ROW.
     * @param row the new row
     */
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
