public class RgbColor {
    public static final int MIN_PART = 0;
    public static final int MAX_PART = 255;
    public static final int DEF_PART = 0;

    private int _red;
    private int _green;
    private int _blue;

    public RgbColor(int red, int green, int blue) {
        _red = DEF_PART;
        _green = DEF_PART;
        _blue = DEF_PART;
        setRed(red);
        setGreen(green);
        setBlue(blue);
    }

    public int getRed() {
        return _red;
    }

    public int getGreen() {
        return _green;
    }

    public int getBlue() {
        return _blue;
    }

    public void setRed(int red) {
        if (validPart(red)) {
            _red = red;
        }
    }

    public void setGreen(int green) {
        if (validPart(green)) {
            _green = green;
        }
    }

    public void setBlue(int blue) {
        if (validPart(blue)) {
            _blue = blue;
        }
    }

    public String toString() {
        return "rgb(" + _red + ", " + _green + ", " + _blue + ")";
    }

    public boolean equals(RgbColor other) {
        if (_red == other._red && _green == other._green && _blue == other._blue) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validPart(int part) {
        if (part >= MIN_PART && part <= MAX_PART) {
            return true;
        } else {
            return false;
        }
    }
}
