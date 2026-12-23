/**
 * A bookmark that keeps the page where the reader stopped in a book.
 * @author Java course
 * @version 1.0
 */
public class Bookmark {
    /** The first page of a book */
    public static final int MIN_PAGE = 1;

    private String _title;
    private int _page;

    /**
     * Constructs a bookmark in the given book, at the given page.
     * @param title the title of the book
     * @param page the page number. If less than MIN_PAGE, it is set to MIN_PAGE
     */
    public Bookmark(String title, int page) {
        _title = title;
        if (page >= MIN_PAGE) {
            _page = page;
        } else {
            _page = MIN_PAGE;
        }
    }

    /**
     * Returns the page of the bookmark.
     * @return the page number
     */
    public int getPage() {
        return _page;
    }

    /**
     * Moves the bookmark forward after reading.
     * @param pages the number of pages that were read. If it is not positive, nothing changes
     */
    public void read(int pages) {
        if (pages > 0) {
            _page = _page + pages;
        }
    }

    /**
     * Moves the bookmark to another page, forward or back.
     * @param page the new page number. If less than MIN_PAGE, nothing changes
     */
    public void moveTo(int page) {
        if (page >= MIN_PAGE) {
            _page = page;
        }
    }

    /**
     * Returns the number of pages between this bookmark and another one.
     * @param other the other bookmark
     * @return the number of pages between the two, always positive or 0
     */
    public int pagesTo(Bookmark other) {
        return Math.abs(_page - other._page);
    }

    /**
     * Returns the bookmark as a string.
     * @return the title and the page, such as: Dune, page 40
     */
    public String toString() {
        return _title + ", page " + _page;
    }
}
