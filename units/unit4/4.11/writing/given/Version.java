/**
 * A version of an app, with three parts: major, minor and patch.
 * @author Java course
 * @version 1.0
 */
public class Version {
    /** The smallest value of every part */
    public static final int MIN_PART = 0;
    /** The largest value of every part */
    public static final int MAX_PART = 99;
    /** Default value of a part, used when the part is out of range */
    public static final int DEF_PART = 0;

    private int _major;
    private int _minor;
    private int _patch;

    /**
     * Constructs a version with the given parts.
     * Every part is from MIN_PART to MAX_PART. A part out of range is set to DEF_PART.
     * @param major the major part, the most important one
     * @param minor the minor part
     * @param patch the patch part, the least important one
     */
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

    /**
     * Returns the version as a string.
     * @return the three parts with points between them, such as: 2.10.3
     */
    public String toString() {
        return _major + "." + _minor + "." + _patch;
    }

    /**
     * Returns the major part.
     * @return the major part
     */
    public int getMajor() {
        return _major;
    }

    /**
     * Returns the minor part.
     * @return the minor part
     */
    public int getMinor() {
        return _minor;
    }

    /**
     * Returns the patch part.
     * @return the patch part
     */
    public int getPatch() {
        return _patch;
    }

    /**
     * Changes the major part.
     * @param major the new major part, from MIN_PART to MAX_PART.
     * If out of range, nothing changes
     */
    public void setMajor(int major) {
        if (validPart(major)) {
            _major = major;
        }
    }

    /**
     * Changes the minor part.
     * @param minor the new minor part, from MIN_PART to MAX_PART.
     * If out of range, nothing changes
     */
    public void setMinor(int minor) {
        if (validPart(minor)) {
            _minor = minor;
        }
    }

    /**
     * Changes the patch part.
     * @param patch the new patch part, from MIN_PART to MAX_PART.
     * If out of range, nothing changes
     */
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

    /**
     * Checks if this version and another one are the same.
     * @param other the other version
     * @return true if all three parts are the same, false otherwise
     */
    public boolean equals(Version other) {
        if (_major == other._major && _minor == other._minor && _patch == other._patch) {
            return true;
        } else {
            return false;
        }
    }

    /**
     * Checks if this version is newer than another one.
     * The major parts are compared first, then the minor parts, and then the patch parts.
     * @param other the other version
     * @return true if this version is newer. false if it is older or if the versions are the same
     */
    public boolean isNewerThan(Version other) {
        return _major > other._major
            || (_major == other._major && _minor > other._minor)
            || (_major == other._major && _minor == other._minor && _patch > other._patch);
    }

    /**
     * Checks if this version is older than another one.
     * @param other the other version
     * @return true if this version is older. false if it is newer or if the versions are the same
     */
    public boolean isOlderThan(Version other) {
        return other.isNewerThan(this);
    }

    /**
     * Returns the next patch version. This version does not change.
     * It is assumed that the patch part is less than MAX_PART.
     * @return a new version, with the patch part larger by 1
     */
    public Version nextPatch() {
        return new Version(_major, _minor, _patch + 1);
    }

    /**
     * Returns the next minor version. This version does not change.
     * It is assumed that the minor part is less than MAX_PART.
     * @return a new version, with the minor part larger by 1 and the patch part set to MIN_PART
     */
    public Version nextMinor() {
        return new Version(_major, _minor + 1, MIN_PART);
    }

    /**
     * Returns the next major version. This version does not change.
     * It is assumed that the major part is less than MAX_PART.
     * @return a new version, with the major part larger by 1 and the other parts set to MIN_PART
     */
    public Version nextMajor() {
        return new Version(_major + 1, MIN_PART, MIN_PART);
    }

    /**
     * Returns the next version, by the given level. This version does not change.
     * It is assumed that the part that grows is less than MAX_PART.
     * @param level the part that grows: 1 for major, 2 for minor, 3 for patch
     * @return a new version, where the smaller parts are set to MIN_PART.
     * For any other level, a new version with the same parts
     */
    public Version next(int level) {
        if (level == 1) {
            return nextMajor();
        } else if (level == 2) {
            return nextMinor();
        } else if (level == 3) {
            return nextPatch();
        }
        return new Version(_major, _minor, _patch);
    }
}
