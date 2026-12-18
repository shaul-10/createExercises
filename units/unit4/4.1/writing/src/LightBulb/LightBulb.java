public class LightBulb {
    private String _type;
    private int _watts;
    private boolean _on;

    public LightBulb(String type, int watts, boolean on) {
        _type = type;
        _watts = watts;
        _on = on;
    }

    public String toString() {
        return _type + " " + _watts + "W (" + (_on ? "on" : "off") + ")";
    }
}
