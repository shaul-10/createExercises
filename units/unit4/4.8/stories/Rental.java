public class Rental {
    public static final int MIN_DAYS = 1;
    public static final int MAX_DAYS = 30;
    public static final int DEF_DAYS = 7;

    private String _item;
    private CalDate _start;
    private int _days;

    public Rental(String item, int day, int month, int year, int days) {
        _item = item;
        _start = new CalDate(day, month, year);
        if (days >= MIN_DAYS && days <= MAX_DAYS) {
            _days = days;
        } else {
            _days = DEF_DAYS;
        }
    }

    public String toString() {
        return _item + " from " + _start + " for " + _days + (_days == 1 ? " day" : " days");
    }

    public String getItem() {
        return _item;
    }

    public CalDate getStart() {
        return new CalDate(_start);
    }

    public int getDays() {
        return _days;
    }
}
