/**
 * Automated tests for the relations of the class Badge: equals and newerThan.
 * Every test prints one line: msg : exp=..., act=... - pass (or - Error).
 */
public class BadgeTester {
    public static void main(String [] args) {
        Badge b1 = new Badge("Notes", 2, 4, 1);
        String part = "No";
        Badge b2 = new Badge(part + "tes", 2, 4, 1);

        // equals: an equal pair, and a difference in each attribute on its own
        assertEquals("test #1 equal badges", true, b1.equals(b2));
        assertEquals("test #2 other app", false, b1.equals(new Badge("Maps", 2, 4, 1)));
        assertEquals("test #3 other major", false, b1.equals(new Badge("Notes", 3, 4, 1)));
        assertEquals("test #4 other minor", false, b1.equals(new Badge("Notes", 2, 5, 1)));
        assertEquals("test #5 other patch", false, b1.equals(new Badge("Notes", 2, 4, 2)));

        // newerThan: both directions, and an equal version
        Badge b3 = new Badge("Notes", 2, 5, 0);
        assertEquals("test #6 2.5.0 newer than 2.4.1", true, b3.newerThan(b1));
        assertEquals("test #7 2.4.1 newer than 2.5.0", false, b1.newerThan(b3));
        assertEquals("test #8 equal versions", false, b1.newerThan(b2));
        Badge b4 = new Badge("Notes", 2, 4, 2);
        assertEquals("test #9 newer patch", true, b4.newerThan(b1));
    }

    public static void assertEquals(String msg, boolean exp, boolean act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp == act ? " - pass" : " - Error");
    }
}
