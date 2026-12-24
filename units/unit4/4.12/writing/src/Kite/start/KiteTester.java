/**
 * The class Kite (Kite.java, with Point.java) is given: do not change it.
 * The tests in main are written. Complete the three methods assertEquals, for int,
 * boolean and String. Each one prints one line:
 *     msg : exp=..., act=... - pass
 * and - Error in place of - pass when the expected and the actual values are different.
 * Compare String values with equals.
 *
 * Check yourself:
 * - With the given Kite.java every line ends with - pass.
 * - The folder bug holds another Kite.java, with a bug. Put it in place of the given file
 *   and run again: at least one line must end with - Error.
 */
public class KiteTester {
    public static void main(String [] args) {
        Kite k1 = new Kite("red", 20, 30, 120);
        assertEquals("test #1 toString", "red kite at (20, 30), height 120", k1.toString());
        String part = "gre";
        Kite k2 = new Kite(part + "en", 5, 5, 300);
        assertEquals("test #2 color", "green", k2.getColor());
        assertEquals("test #3 height above MAX_HEIGHT", 50, k2.getHeight());
        k1.setHeight(200);
        assertEquals("test #4 setHeight(200)", 200, k1.getHeight());
        k1.setHeight(201);
        assertEquals("test #5 setHeight(201)", 200, k1.getHeight());
        k1.setHeight(10);
        assertEquals("test #6 setHeight(10)", 10, k1.getHeight());
        k1.setHeight(9);
        assertEquals("test #7 setHeight(9)", 10, k1.getHeight());
        assertEquals("test #8 k1 higher than k2", false, k1.isHigherThan(k2));
        assertEquals("test #9 k2 higher than k1", true, k2.isHigherThan(k1));
        Kite k3 = new Kite("blue", 60, 70, 50);
        assertEquals("test #10 same height", false, k2.isHigherThan(k3));
        Point p = k1.getPlace();
        p.setX(99);
        assertEquals("test #11 getPlace aliasing", 20, k1.getPlace().getX());
    }

    public static void assertEquals(String msg, int exp, int act) {
        // TODO
    }

    public static void assertEquals(String msg, boolean exp, boolean act) {
        // TODO
    }

    public static void assertEquals(String msg, String exp, String act) {
        // TODO
    }
}
