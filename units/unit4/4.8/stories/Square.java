/**
 * A square on a chess board, with a column letter and a row number.
 * @author Java course
 * @version 1.0
 */
public class Square {
    /** The first column, on the left side of the board */
    public static final char MIN_COLUMN = 'a';
    /** The last column, on the right side of the board */
    public static final char MAX_COLUMN = 'h';
    /** Default column, used when the column is out of range */
    public static final char DEF_COLUMN = 'a';
    /** The first row, at the bottom of the board */
    public static final int MIN_ROW = 1;
    /** The last row, at the top of the board */
    public static final int MAX_ROW = 8;
    /** Default row, used when the row is out of range */
    public static final int DEF_ROW = 1;

    private char _column;
    private int _row;

    /**
     * Constructs a square with the given column and row.
     * @param column the column, a small letter from MIN_COLUMN to MAX_COLUMN.
     * If out of range, it is set to DEF_COLUMN
     * @param row the row, from MIN_ROW to MAX_ROW. If out of range, it is set to DEF_ROW
     */
    public Square(char column, int row) {
        if (validColumn(column)) {
            _column = column;
        } else {
            _column = DEF_COLUMN;
        }
        if (validRow(row)) {
            _row = row;
        } else {
            _row = DEF_ROW;
        }
    }

    /**
     * Constructs a copy of another square.
     * @param other the square to copy
     */
    public Square(Square other) {
        _column = other._column;
        _row = other._row;
    }

    /**
     * Returns the square as a string.
     * @return the column and the row without a space, such as: e4
     */
    public String toString() {
        return "" + _column + _row;
    }

    /**
     * Returns the column.
     * @return the letter of the column
     */
    public char getColumn() {
        return _column;
    }

    /**
     * Returns the row.
     * @return the row number
     */
    public int getRow() {
        return _row;
    }

    /**
     * Changes the column.
     * @param column the new column, a small letter from MIN_COLUMN to MAX_COLUMN.
     * If out of range, nothing changes
     */
    public void setColumn(char column) {
        if (validColumn(column)) {
            _column = column;
        }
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

    private boolean validColumn(char column) {
        if (column >= MIN_COLUMN && column <= MAX_COLUMN) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validRow(int row) {
        if (row >= MIN_ROW && row <= MAX_ROW) {
            return true;
        } else {
            return false;
        }
    }

    /**
     * Checks if this square and another one are the same.
     * @param other the other square
     * @return true if the column and the row are the same, false otherwise
     */
    public boolean equals(Square other) {
        if (_column == other._column && _row == other._row) {
            return true;
        } else {
            return false;
        }
    }

    /**
     * Checks if this square is to the left of another one. The rows do not matter.
     * @param other the other square
     * @return true if the column of this square comes before the column of the other one.
     * false otherwise, also in the same column
     */
    public boolean isLeftOf(Square other) {
        return _column < other._column;
    }

    /**
     * Checks if this square and another one are in the same row.
     * @param other the other square
     * @return true if the rows are the same, false otherwise
     */
    public boolean sameRow(Square other) {
        return _row == other._row;
    }

    /**
     * Checks if this square and another one are in the same column.
     * @param other the other square
     * @return true if the columns are the same, false otherwise
     */
    public boolean sameColumn(Square other) {
        return _column == other._column;
    }

    /**
     * Returns the square after a move on the board. This square does not change.
     * @param cols the columns to move to the right. A negative number moves to the left
     * @param rows the rows to move up. A negative number moves down
     * @return a new square. A column out of the board is set to DEF_COLUMN,
     * and a row out of the board is set to DEF_ROW
     */
    public Square move(int cols, int rows) {
        return new Square((char) (_column + cols), _row + rows);
    }

    /**
     * Returns the distance between this square and another one, in moves of a king.
     * In one move a king goes one square in any direction, also diagonally.
     * @param other the other square
     * @return the smallest number of moves, always positive or 0
     */
    public int distance(Square other) {
        return Math.max(Math.abs(_column - other._column), Math.abs(_row - other._row));
    }

    /**
     * Checks if this square and another one are on the same diagonal.
     * @param other the other square
     * @return true if the number of columns between the squares is equal to the number of rows between
     * them, also when it is the same square. false otherwise
     */
    public boolean sameDiagonal(Square other) {
        return Math.abs(_column - other._column) == Math.abs(_row - other._row);
    }
}
