public class Kiln {
    public static final int MAX_TEMP = 1300;

    private String _model;
    private int _temp;

    public Kiln(String model, int temp) {
        _model = model;
        _temp = temp;
    }

    public String toString() {
        return _model + " " + _temp + "C" + mark();
    }

    public Kiln hotter(int degrees) {
        return new Kiln(_model, Math.min(_temp + degrees, MAX_TEMP));
    }

    // a helper method
    private String mark() {
        if (_temp == MAX_TEMP) {
            return " (max)";
        }
        return "";
    }
}
