public class Banner {
    private String _text;
    private Point _start;
    private int _length;

    public Banner(String text, int x, int y, int length) {
        _text = text;
        _start = new Point(x, y);
        _length = length;
    }

    public String toString() {
        return _text + " from " + _start + " to " + getEnd();
    }

    public Point getEnd() {
        return _start.moveRight(_length);
    }

    public boolean overlap(Banner other) {
        return _start.getY() == other._start.getY() &&
               (other._start.isLeftOf(_start) && _start.isLeftOf(other.getEnd()) ||
                _start.isLeftOf(other._start) && other._start.isLeftOf(getEnd()));
    }
}
