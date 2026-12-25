public class Plugin {
    private String _name;
    private Version _min;
    private Version _max;

    public Plugin(String name, Version min, Version max) {
        _name = name;
        _min = new Version(min.getMajor(), min.getMinor(), min.getPatch());
        _max = new Version(max.getMajor(), max.getMinor(), max.getPatch());
    }

    public String toString() {
        return _name + " for " + _min + " to " + _max;
    }
}
