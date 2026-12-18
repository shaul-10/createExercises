public class Version {
    private int _major;
    private int _minor;
    private int _patch;

    public Version(int major, int minor, int patch) {
        _major = major;
        _minor = minor;
        _patch = patch;
    }

    public String toString() {
        return _major + "." + _minor + "." + _patch;
    }
}
