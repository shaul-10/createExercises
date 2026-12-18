public class CookieBatch {
    public static final int MIN_COOKIES = 1;
    public static final int DEF_COOKIES = 12;
    public static final int MIN_SUGAR = 0;
    public static final int DEF_SUGAR = 240;

    private int _cookies;
    private int _sugar;

    public CookieBatch(int cookies, int sugar) {
        if (cookies >= MIN_COOKIES) {
            _cookies = cookies;
        } else {
            _cookies = DEF_COOKIES;
        }
        if (sugar >= MIN_SUGAR) {
            _sugar = sugar;
        } else {
            _sugar = DEF_SUGAR;
        }
    }

    public int sugarPerCookie() {
        return _sugar / _cookies;
    }

    public CookieBatch scaled(int cookies) {
        return new CookieBatch(cookies, sugarPerCookie() * cookies);
    }

    public String toString() {
        return _cookies + " cookies, " + _sugar + " g sugar";
    }
}
