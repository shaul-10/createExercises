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

    // a helper method
    private String mark() {
        if (_temp == MAX_TEMP) {
            return " (max)";
        }
        return "";
    }
}
