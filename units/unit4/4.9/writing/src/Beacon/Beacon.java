public class Beacon {
    private String _name;
    private Point _place;

    public Beacon(String name, int x, int y) {
        _name = name;
        _place = new Point(x, y);
    }

    public String toString() {
        return _name + " " + _place;
    }

    public String getName() {
        return _name;
    }

    public Point getPlace() {
        return new Point(_place);
    }

    public void setName(String name) {
        _name = name;
    }

    public void setPlace(Point place) {
        _place = new Point(place);
    }
}
