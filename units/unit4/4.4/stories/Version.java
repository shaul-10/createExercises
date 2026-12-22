public class Version {
    public static final int MIN_PART = 0;
    public static final int MAX_PART = 99;
    public static final int DEF_PART = 0;

    private int _major;
    private int _minor;
    private int _patch;

    public Version(int major, int minor, int patch) {
        if (validPart(major)) {
            _major = major;
        } else {
            _major = DEF_PART;
        }
        if (validPart(minor)) {
            _minor = minor;
        } else {
            _minor = DEF_PART;
        }
        if (validPart(patch)) {
            _patch = patch;
        } else {
            _patch = DEF_PART;
        }
    }

    public String toString() {
        return _major + "." + _minor + "." + _patch;
    }

    public int getMajor() {
        return _major;
    }

    public int getMinor() {
        return _minor;
    }

    public int getPatch() {
        return _patch;
    }

    public void setMajor(int major) {
        if (validPart(major)) {
            _major = major;
        }
    }

    public void setMinor(int minor) {
        if (validPart(minor)) {
            _minor = minor;
        }
    }

    public void setPatch(int patch) {
        if (validPart(patch)) {
            _patch = patch;
        }
    }

    private boolean validPart(int part) {
        if (part >= MIN_PART && part <= MAX_PART) {
            return true;
        } else {
            return false;
        }
    }

    public boolean equals(Version other) {
        if (_major == other._major && _minor == other._minor && _patch == other._patch) {
            return true;
        } else {
            return false;
        }
    }

    public boolean isNewerThan(Version other) {
        return _major > other._major
            || (_major == other._major && _minor > other._minor)
            || (_major == other._major && _minor == other._minor && _patch > other._patch);
    }

    public boolean isOlderThan(Version other) {
        return other.isNewerThan(this);
    }
}
