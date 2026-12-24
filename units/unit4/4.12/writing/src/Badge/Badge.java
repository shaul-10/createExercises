/**
 * A version badge of an app: the name of the app and its version.
 *
 * @author Course team
 * @version 4.12
 */
public class Badge {
    private String _app;
    private Version _version;

    /**
     * Creates a badge. Each part of the version is checked by the class Version.
     *
     * @param app the name of the app
     * @param major the major part of the version
     * @param minor the minor part of the version
     * @param patch the patch part of the version
     */
    public Badge(String app, int major, int minor, int patch) {
        _app = app;
        _version = new Version(major, minor, patch);
    }

    /**
     * Returns the name of the app.
     *
     * @return the name of the app
     */
    public String getApp() {
        return _app;
    }

    /**
     * Returns a copy of the version.
     *
     * @return a copy of the version
     */
    public Version getVersion() {
        return new Version(_version.getMajor(), _version.getMinor(), _version.getPatch());
    }

    /**
     * Checks whether two badges are equal: the same app name and the same version.
     *
     * @param other the other badge
     * @return true if the app names and the versions are equal
     */
    public boolean equals(Badge other) {
        return _app.equals(other._app) && _version.equals(other._version);
    }

    /**
     * Checks whether the version of this badge is newer than the version of another badge.
     *
     * @param other the other badge
     * @return true if this version is newer
     */
    public boolean newerThan(Badge other) {
        return _version.isNewerThan(other._version);
    }

    /**
     * Returns the badge as text, for example Notes 2.4.1
     *
     * @return the app name and the version
     */
    public String toString() {
        return _app + " " + _version;
    }
}
