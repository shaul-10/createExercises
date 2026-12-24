/**
 * Automated tests for the class Kite.
 * Every test prints one line: msg : exp=..., act=... - pass (or - Error).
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
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp == act ? " - pass" : " - Error");
    }

    public static void assertEquals(String msg, boolean exp, boolean act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp == act ? " - pass" : " - Error");
    }

    public static void assertEquals(String msg, String exp, String act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp.equals(act) ? " - pass" : " - Error");
    }
}
