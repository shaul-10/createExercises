public class Sticker {
    private String _name;
    private Point _place;

    public Sticker(String name, int x, int y) {
        _name = name;
        _place = new Point(x, y);
    }

    public String toString() {
        return _name + " at " + _place;
    }

    public Sticker moved(int dx, int dy) {
        Point place = _place.move(dx, dy);
        return new Sticker(_name, place.getX(), place.getY());
    }
}
