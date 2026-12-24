public class Frame {
    public static final int MIN_SIZE = 1;
    public static final int MAX_SIZE = 100;
    public static final int DEF_SIZE = 10;

    private String _name;
    private Point _corner;
    private int _width;
    private int _height;

    public Frame(String name, int x, int y, int width, int height) {
        _name = name;
        _corner = new Point(x, y);
        if (width >= MIN_SIZE && width <= MAX_SIZE) {
            _width = width;
        } else {
            _width = DEF_SIZE;
        }
        if (height >= MIN_SIZE && height <= MAX_SIZE) {
            _height = height;
        } else {
            _height = DEF_SIZE;
        }
    }

    public String toString() {
        return _name + " at " + _corner + ", " + _width + " x " + _height;
    }
}
