/**
 * Automated tests for the class Locker: the constructor and setCode, by the kinds of values
 * of the test table.
 * Every test prints one line: msg : exp=..., act=... - pass (or - Error).
 */
public class LockerTester {
    public static void main(String [] args) {
        // the number: each limit, inside, just outside each limit, far outside
        Locker l1 = new Locker(1, 3, 1, 5000);
        assertEquals("test #1 number MIN_NUMBER", 1, l1.getNumber());
        Locker l2 = new Locker(200, 3, 1, 5000);
        assertEquals("test #2 number MAX_NUMBER", 200, l2.getNumber());
        Locker l3 = new Locker(150, 3, 1, 5000);
        assertEquals("test #3 number inside", 150, l3.getNumber());
        Locker l4 = new Locker(0, 3, 1, 5000);
        assertEquals("test #4 number below MIN_NUMBER", 100, l4.getNumber());
        assertEquals("test #5 code not changed by the number", 5000, l4.getCode());
        Locker l5 = new Locker(201, 3, 1, 5000);
        assertEquals("test #6 number above MAX_NUMBER", 100, l5.getNumber());
        Locker l6 = new Locker(-50, 3, 1, 5000);
        assertEquals("test #7 number far outside", 100, l6.getNumber());

        // the code in the constructor
        Locker l7 = new Locker(15, 3, 1, 1000);
        assertEquals("test #8 code MIN_CODE", 1000, l7.getCode());
        Locker l8 = new Locker(15, 3, 1, 9999);
        assertEquals("test #9 code MAX_CODE", 9999, l8.getCode());
        Locker l9 = new Locker(15, 3, 1, 999);
        assertEquals("test #10 code below MIN_CODE", 1234, l9.getCode());
        assertEquals("test #11 number not changed by the code", 15, l9.getNumber());
        Locker l10 = new Locker(15, 3, 1, 10000);
        assertEquals("test #12 code above MAX_CODE", 1234, l10.getCode());

        // setCode
        l1.setCode(1000);
        assertEquals("test #13 setCode(1000)", 1000, l1.getCode());
        l1.setCode(9999);
        assertEquals("test #14 setCode(9999)", 9999, l1.getCode());
        l1.setCode(999);
        assertEquals("test #15 setCode(999)", 9999, l1.getCode());
        l1.setCode(10000);
        assertEquals("test #16 setCode(10000)", 9999, l1.getCode());
    }

    public static void assertEquals(String msg, int exp, int act) {
        System.out.print(msg + " : exp=" + exp + ", act=" + act);
        System.out.println(exp == act ? " - pass" : " - Error");
    }
}
