public class Square {
    private char _column;
    private int _row;

    public Square(char column, int row) {
        _column = column;
        _row = row;
    }

    public String toString() {
        return "" + _column + _row;
    }
}
