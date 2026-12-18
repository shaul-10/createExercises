public class WifiNetwork {
    public static final int MIN_NAME_LENGTH = 1;
    public static final int MAX_NAME_LENGTH = 15;
    public static final int MIN_PASSWORD_LENGTH = 8;
    public static final String DEF_NAME = "Home";
    public static final String DEF_PASSWORD = "12345678";

    private String _name;
    private String _password;

    public WifiNetwork(String name, String password) {
        if (validName(name)) {
            _name = name;
        } else {
            _name = DEF_NAME;
        }
        if (validPassword(password)) {
            _password = password;
        } else {
            _password = DEF_PASSWORD;
        }
    }

    public String getName() {
        return _name;
    }

    public String getPassword() {
        return _password;
    }

    public void setName(String name) {
        if (validName(name)) {
            _name = name;
        }
    }

    public void setPassword(String password) {
        if (validPassword(password)) {
            _password = password;
        }
    }

    private boolean validName(String name) {
        if (name.length() >= MIN_NAME_LENGTH && name.length() <= MAX_NAME_LENGTH) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validPassword(String password) {
        if (password.length() >= MIN_PASSWORD_LENGTH) {
            return true;
        } else {
            return false;
        }
    }
}
