public class Move {
    private String _piece;
    private Square _from;
    private Square _to;

    public Move(String piece, char fromColumn, int fromRow, char toColumn, int toRow) {
        _piece = piece;
        _from = new Square(fromColumn, fromRow);
        _to = new Square(toColumn, toRow);
    }

    public String toString() {
        return _piece + " " + _from + "-" + _to;
    }
}
