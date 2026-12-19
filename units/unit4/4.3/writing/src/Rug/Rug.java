public class Rug {
    public static final int MIN_SIZE = 50;
    public static final int MAX_SIZE = 400;
    public static final int DEF_SIZE = 100;

    private int _width;
    private int _length;
    private String _color;

    public Rug(int width, int length, String color) {
        if (validSize(width)) {
            _width = width;
        } else {
            _width = DEF_SIZE;
        }
        if (validSize(length)) {
            _length = length;
        } else {
            _length = DEF_SIZE;
        }
        _color = color;
    }

    public int getWidth() {
        return _width;
    }

    public int getLength() {
        return _length;
    }

    public String getColor() {
        return _color;
    }

    public boolean equals(Rug other) {
        if (_width == other._width && _length == other._length && _color.equals(other._color)) {
            return true;
        } else {
            return false;
        }
    }

    public boolean sameSize(Rug other) {
        if (_width == other._width && _length == other._length) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validSize(int size) {
        if (size >= MIN_SIZE && size <= MAX_SIZE) {
            return true;
        } else {
            return false;
        }
    }
}
