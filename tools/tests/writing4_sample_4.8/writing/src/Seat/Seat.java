/**
 * A seat in a theatre hall.
 * @author Java course
 * @version 1.0
 */
public class Seat {
    private int _row;
    private int _number;

    /**
     * Constructs a seat with the given row and seat number.
     * @param row the row
     * @param number the seat number in the row
     */
    public Seat(int row, int number) {
        _row = row;
        _number = number;
    }

    /**
     * Returns the row.
     * @return the row number
     */
    public int getRow() {
        return _row;
    }

    /**
     * Returns the seat number.
     * @return the seat number in the row
     */
    public int getNumber() {
        return _number;
    }

    /**
     * Changes the row.
     * @param row the new row
     */
    public void setRow(int row) {
        _row = row;
    }

    /**
     * Checks if this seat and another one are the same.
     * @param other the other seat
     * @return true if the row and the seat number are the same, false otherwise
     */
    public boolean equals(Seat other) {
        return _row == other._row && _number == other._number;
    }

    /**
     * Returns the seat as a string.
     * @return the row and the seat number, such as: row 5 seat 12
     */
    public String toString() {
        return "row " + _row + " seat " + _number;
    }

    /**
     * Constructs a copy of another seat.
     * @param other the seat to copy
     */
    public Seat(Seat other) {
        _row = other._row;
        _number = other._number;
    }
}
