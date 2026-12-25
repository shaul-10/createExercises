public class Move {
    private String _piece;
    private Square _from;
    private Square _to;

    public Move(String piece, char fromColumn, int fromRow, char toColumn, int toRow) {
        _piece = piece;
        _from = new Square(fromColumn, fromRow);
        _to = new Square(toColumn, toRow);
    }

    public Move(String piece, Square from, Square to) {
        this(piece, from.getColumn(), from.getRow(), to.getColumn(), to.getRow());
    }

    public String toString() {
        return _piece + " " + _from + "-" + _to;
    }

    public String getPiece() {
        return _piece;
    }

    public Square getFrom() {
        return new Square(_from);
    }

    public Square getTo() {
        return new Square(_to);
    }

    public void setPiece(String piece) {
        _piece = piece;
    }

    public void setFrom(Square from) {
        _from = new Square(from);
    }

    public void setTo(Square to) {
        _to = new Square(to);
    }

    public boolean equals(Move other) {
        return _piece.equals(other._piece) && _from.equals(other._from) && _to.equals(other._to);
    }

    public boolean isReverseOf(Move other) {
        return _piece.equals(other._piece) && _from.equals(other._to) && _to.equals(other._from);
    }

    public boolean continuesWith(Move other) {
        return _to.equals(other._from);
    }

    public boolean isStraight() {
        return _from.sameRow(_to) || _from.sameColumn(_to);
    }

    public Move reverse() {
        return new Move(_piece, _to.getColumn(), _to.getRow(), _from.getColumn(), _from.getRow());
    }
}
