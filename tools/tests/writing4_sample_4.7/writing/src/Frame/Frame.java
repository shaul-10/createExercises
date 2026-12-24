public class Frame {
    private Point _topLeft;
    private Point _bottomRight;

    public Frame(Point topLeft, Point bottomRight) {
        _topLeft = topLeft;
        _bottomRight = bottomRight;
    }

    public int width() {
        return _bottomRight.getX() - _topLeft.getX();
    }

    public int height() {
        return _bottomRight.getY() - _topLeft.getY();
    }
}
