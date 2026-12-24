public class App {
    public static final int MIN_SIZE = 1;
    public static final int DEF_SIZE = 50;

    private String _name;
    private Version _version;
    private int _size;

    public App(String name, int major, int minor, int patch, int size) {
        _name = name;
        _version = new Version(major, minor, patch);
        if (size >= MIN_SIZE) {
            _size = size;
        } else {
            _size = DEF_SIZE;
        }
    }

    public String toString() {
        return _name + " " + _version + " (" + _size + " MB)";
    }
}
