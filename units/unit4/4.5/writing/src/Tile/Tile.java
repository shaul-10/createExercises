public class Tile {
    public static final int MIN_SIDE = 1;
    public static final int MAX_SIDE = 100;
    public static final int DEF_SIDE = 10;

    private int _width;
    private int _height;

    public Tile(int width, int height) {
        if (width >= MIN_SIDE && width <= MAX_SIDE) {
            _width = width;
        } else {
            _width = DEF_SIDE;
        }
        if (height >= MIN_SIDE && height <= MAX_SIDE) {
            _height = height;
        } else {
            _height = DEF_SIDE;
        }
    }

    public int area() {
        return _width * _height;
    }

    public int perimeter() {
        return 2 * (_width + _height);
    }

    public Tile rotated() {
        return new Tile(_height, _width);
    }

    public int areaDifference(Tile other) {
        return Math.abs(area() - other.area());
    }

    public String toString() {
        return _width + "x" + _height + " cm";
    }
}
