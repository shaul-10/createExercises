/**
 * A seat in a theatre hall, with a row number and a seat number in the row.
 * The seats are in order: seat by seat in a row, and then the next row.
 * @author Java course
 * @version 1.0
 */
public class Seat {
    /** The first row in the hall */
    public static final int MIN_ROW = 1;
    /** The last row in the hall */
    public static final int MAX_ROW = 30;
    /** Default row, used when the row is out of range */
    public static final int DEF_ROW = 1;
    /** The first seat number in a row */
    public static final int MIN_NUMBER = 1;
    /** The last seat number in a row */
    public static final int MAX_NUMBER = 40;
    /** Default seat number, used when the seat number is out of range */
    public static final int DEF_NUMBER = 1;

    private int _row;
    private int _number;

    /**
     * Constructs a seat with the given row and seat number.
     * @param row the row, from MIN_ROW to MAX_ROW. If out of range, it is set to DEF_ROW
     * @param number the seat number in the row, from MIN_NUMBER to MAX_NUMBER.
     * If out of range, it is set to DEF_NUMBER
     */
    public Seat(int row, int number) {
        if (validRow(row)) {
            _row = row;
        } else {
            _row = DEF_ROW;
        }
        if (validNumber(number)) {
            _number = number;
        } else {
            _number = DEF_NUMBER;
        }
    }

    /**
     * Constructs a copy of another seat.
     * @param other the seat to copy
     */
    public Seat(Seat other) {
        _row = other._row;
        _number = other._number;
    }

    /**
     * Returns the seat as a string.
     * @return the row and the seat number, such as: row 5 seat 12
     */
    public String toString() {
        return "row " + _row + " seat " + _number;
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
     * @param row the new row, from MIN_ROW to MAX_ROW.
     * If out of range, nothing changes
     */
    public void setRow(int row) {
        if (validRow(row)) {
            _row = row;
        }
    }

    /**
     * Changes the seat number.
     * @param number the new seat number, from MIN_NUMBER to MAX_NUMBER.
     * If out of range, nothing changes
     */
    public void setNumber(int number) {
        if (validNumber(number)) {
            _number = number;
        }
    }

    private boolean validRow(int row) {
        if (row >= MIN_ROW && row <= MAX_ROW) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validNumber(int number) {
        if (number >= MIN_NUMBER && number <= MAX_NUMBER) {
            return true;
        } else {
            return false;
        }
    }

    /**
     * Checks if this seat and another one are the same.
     * @param other the other seat
     * @return true if the row and the seat number are the same, false otherwise
     */
    public boolean equals(Seat other) {
        if (_row == other._row && _number == other._number) {
            return true;
        } else {
            return false;
        }
    }

    /**
     * Checks if this seat comes before another one in the hall.
     * @param other the other seat
     * @return true if this seat is in an earlier row, or in the same row with a smaller seat number.
     * false otherwise, also when the seats are the same
     */
    public boolean before(Seat other) {
        return _row < other._row || (_row == other._row && _number < other._number);
    }

    /**
     * Checks if this seat and another one are in the same row.
     * @param other the other seat
     * @return true if the rows are the same, false otherwise
     */
    public boolean sameRow(Seat other) {
        return _row == other._row;
    }

    /**
     * Returns the next seat in the hall. This seat does not change.
     * @return a new seat: the next one in the row, or the first seat of the next row after the last
     * seat in a row. After the last seat in the hall, the row is set to DEF_ROW
     */
    public Seat getNext() {
        return getNext(1);
    }

    /**
     * Returns the seat that comes the given number of seats after this one. This seat does not change.
     * @param seats the number of seats to move forward. It is assumed that it is not negative
     * @return a new seat. After the last seat in a row the count goes on in the next row.
     * If the new row is more than MAX_ROW, the row is set to DEF_ROW
     */
    public Seat getNext(int seats) {
        int place = (_row - 1) * MAX_NUMBER + (_number - 1) + seats;
        return new Seat(place / MAX_NUMBER + 1, place % MAX_NUMBER + 1);
    }

    /**
     * Returns the distance between this seat and another one, in the order of the seats in the hall.
     * @param other the other seat
     * @return the number of seats from one seat to the other, also across rows, always positive or 0
     */
    public int distance(Seat other) {
        int place = (_row - 1) * MAX_NUMBER + _number;
        int otherPlace = (other._row - 1) * MAX_NUMBER + other._number;
        return Math.abs(place - otherPlace);
    }
}
