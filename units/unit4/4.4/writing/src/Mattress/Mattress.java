public class Mattress {
    public static final int MIN_SIZE = 60;
    public static final int MAX_SIZE = 220;
    public static final int DEF_WIDTH = 90;
    public static final int DEF_LENGTH = 190;

    private int _width;
    private int _length;

    public Mattress(int width, int length) {
        if (width >= MIN_SIZE && width <= MAX_SIZE) {
            _width = width;
        } else {
            _width = DEF_WIDTH;
        }
        if (length >= MIN_SIZE && length <= MAX_SIZE) {
            _length = length;
        } else {
            _length = DEF_LENGTH;
        }
    }

    public int getWidth() {
        return _width;
    }

    public int getLength() {
        return _length;
    }

    public boolean largerArea(Mattress other) {
        return _width * _length > other._width * other._length;
    }

    public boolean fitsOn(Mattress other) {
        return (_width <= other._width && _length <= other._length)
            || (_width <= other._length && _length <= other._width);
    }
}
