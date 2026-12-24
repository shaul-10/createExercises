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
}
