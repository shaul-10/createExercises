public class MapPin {
    private String _label;
    private Point _place;

    public MapPin(String label, int x, int y) {
        _label = label;
        _place = new Point(x, y);
    }

    public String toString() {
        return _label + " at " + _place;
    }

    public boolean equals(MapPin other) {
        return _label == other._label && _place == other._place;
    }
}
