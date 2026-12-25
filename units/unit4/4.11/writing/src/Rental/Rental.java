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
        if (validDays(days)) {
            _days = days;
        } else {
            _days = DEF_DAYS;
        }
    }

    public Rental(String item, CalDate start, int days) {
        _item = item;
        _start = new CalDate(start);
        if (validDays(days)) {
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

    public void setItem(String item) {
        _item = item;
    }

    public void setStart(CalDate start) {
        _start = new CalDate(start);
    }

    public void setDays(int days) {
        if (validDays(days)) {
            _days = days;
        }
    }

    private boolean validDays(int days) {
        return days >= MIN_DAYS && days <= MAX_DAYS;
    }

    public boolean equals(Rental other) {
        return _item.equals(other._item) && _start.equals(other._start) && _days == other._days;
    }

    public boolean before(Rental other) {
        return _start.before(other._start);
    }

    public boolean after(Rental other) {
        return other.before(this);
    }

    public boolean longer(Rental other) {
        return _days > other._days;
    }

    public CalDate getReturnDate() {
        return _start.getNext(_days);
    }

    public boolean overlap(Rental other) {
        return _start.before(other.getReturnDate()) && other._start.before(getReturnDate());
    }
}
