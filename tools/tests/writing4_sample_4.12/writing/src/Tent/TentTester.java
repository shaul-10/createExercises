/**
 * Automated tests for the class Tent (the corrected test program).
 * Every test prints one line: msg : exp=..., act=... - pass (or - Error).
 */
public class TentTester {
    public static void main(String [] args) {
        Tent t1 = new Tent(10, 20, 4);
        assertEquals("test #1 x", 10, t1.getPlace().getX());
        assertEquals("test #2 y", 20, t1.getPlace().getY());
        assertEquals("test #3 beds", 4, t1.getBeds());
        Tent t2 = new Tent(10, 20, 9);
        assertEquals("test #4 beds above MAX_BEDS", 2, t2.getBeds());
        Tent t3 = t1.moveTo(30, 40);
        assertEquals("test #5 moveTo", "tent at (30, 40), 4 beds", t3.toString());
        assertEquals("test #6 moveTo original", "tent at (10, 20), 4 beds", t1.toString());
    }

    public static void assertEquals(String msg, int exp, int act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp == act ? " - pass" : " - Error");
    }

    public static void assertEquals(String msg, String exp, String act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp.equals(act) ? " - pass" : " - Error");
    }
}
