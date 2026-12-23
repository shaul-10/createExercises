public class Square {
    public static final char MIN_COLUMN = 'a';
    public static final char MAX_COLUMN = 'h';
    public static final char DEF_COLUMN = 'a';
    public static final int MIN_ROW = 1;
    public static final int MAX_ROW = 8;
    public static final int DEF_ROW = 1;

    private char _column;
    private int _row;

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

    public String toString() {
        return "" + _column + _row;
    }

    public char getColumn() {
        return _column;
    }

    public int getRow() {
        return _row;
    }

    public void setColumn(char column) {
        if (validColumn(column)) {
            _column = column;
        }
    }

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

    public boolean equals(Square other) {
        if (_column == other._column && _row == other._row) {
            return true;
        } else {
            return false;
        }
    }

    public boolean isLeftOf(Square other) {
        return _column < other._column;
    }

    public boolean sameRow(Square other) {
        return _row == other._row;
    }

    public boolean sameColumn(Square other) {
        return _column == other._column;
    }

    public Square move(int cols, int rows) {
        return new Square((char) (_column + cols), _row + rows);
    }

    public int distance(Square other) {
        return Math.max(Math.abs(_column - other._column), Math.abs(_row - other._row));
    }

    public boolean sameDiagonal(Square other) {
        return Math.abs(_column - other._column) == Math.abs(_row - other._row);
    }
}
