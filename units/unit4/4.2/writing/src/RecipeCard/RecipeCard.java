public class RecipeCard {
    public static final int MIN_SERVINGS = 1;
    public static final int MAX_SERVINGS = 12;
    public static final int DEF_SERVINGS = 4;
    public static final int MIN_MINUTES = 1;
    public static final int MAX_MINUTES = 240;
    public static final int DEF_MINUTES = 30;

    private String _name;
    private int _servings;
    private int _minutes;

    public RecipeCard(String name, int servings, int minutes) {
        _name = name;
        if (validServings(servings)) {
            _servings = servings;
        } else {
            _servings = DEF_SERVINGS;
        }
        if (validMinutes(minutes)) {
            _minutes = minutes;
        } else {
            _minutes = DEF_MINUTES;
        }
    }

    public String getName() {
        return _name;
    }

    public int getServings() {
        return _servings;
    }

    public int getMinutes() {
        return _minutes;
    }

    public void setName(String name) {
        _name = name;
    }

    public void setServings(int servings) {
        if (validServings(servings)) {
            _servings = servings;
        }
    }

    public void setMinutes(int minutes) {
        if (validMinutes(minutes)) {
            _minutes = minutes;
        }
    }

    public String toString() {
        return _name + ": " + _servings + " servings, " + _minutes + " min";
    }

    private boolean validServings(int servings) {
        if (servings >= MIN_SERVINGS && servings <= MAX_SERVINGS) {
            return true;
        } else {
            return false;
        }
    }

    private boolean validMinutes(int minutes) {
        if (minutes >= MIN_MINUTES && minutes <= MAX_MINUTES) {
            return true;
        } else {
            return false;
        }
    }
}
