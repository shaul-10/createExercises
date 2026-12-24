public class Treasure {
    private String _name;
    private Point _place;

    public Treasure(String name, int x, int y) {
        _name = name;
        _place = new Point(x, y);
    }

    public String toString() {
        return _name + " at " + _place;
    }

    public String getName() {
        return _name;
    }

    public Point getPlace() {
        return new Point(_place);
    }
}
