public class Dice {
    public static final int MIN_FACES = 4;
    public static final int MAX_FACES = 20;
    public static final int DEF_FACES = 6;

    private int _faces;
    private String _color;

    public Dice(int faces, String color) {
        if (validFaces(faces)) {
            _faces = faces;
        } else {
            _faces = DEF_FACES;
        }
        _color = color;
    }

    public int getFaces() {
        return _faces;
    }

    public String getColor() {
        return _color;
    }

    public boolean equals(Dice other) {
        if (_faces == other._faces && _color.equals(other._color)) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validFaces(int faces) {
        if (faces >= MIN_FACES && faces <= MAX_FACES) {
            return true;
        } else {
            return false;
        }
    }
}
