public class Segment {
    private Point _start;
    private Point _end;

    public Segment(Point start, Point end) {
        _start = start;
        _end = end;
    }

    public Point midpoint() {
        return new Point((_start.getX() + _end.getX()) / 2, (_start.getY() + _end.getY()) / 2);
    }
}
