public class Frame {
    public static final int MIN_SIZE = 1;
    public static final int MAX_SIZE = 100;
    public static final int DEF_SIZE = 10;

    private String _name;
    private Point _corner;
    private int _width;
    private int _height;

    public String toString() {
        return _name + " at " + _corner + ", " + _width + " x " + _height;
    }
}
