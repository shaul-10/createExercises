/**
 * Automated tests for the class Duel.
 * Every test prints one line: msg : exp=..., act=... - pass (or - Error).
 */
public class DuelTester {
    public static void main(String [] args) {
        // constructor, each card on its own, with different values
        Card c1 = new Card(12, 'S');
        Card c2 = new Card(7, 'H');
        Duel d1 = new Duel(c1, c2);
        assertEquals("test #1 toString", "Q of S vs 7 of H", d1.toString());
        c1.setValue(3);
        assertEquals("test #2 constructor aliasing mine", 12, d1.getMine().getValue());
        c2.setValue(9);
        assertEquals("test #3 constructor aliasing theirs", 7, d1.getTheirs().getValue());

        // getters, each card on its own
        Card m = d1.getMine();
        m.setValue(1);
        assertEquals("test #4 getMine aliasing", 12, d1.getMine().getValue());
        Card t = d1.getTheirs();
        t.setValue(2);
        assertEquals("test #5 getTheirs aliasing", 7, d1.getTheirs().getValue());

        // winner
        assertEquals("test #6 winner mine higher", "Q of S", d1.winner().toString());
        Duel d2 = new Duel(new Card(4, 'C'), new Card(10, 'D'));
        assertEquals("test #7 winner theirs higher", "10 of D", d2.winner().toString());
        Duel d3 = new Duel(new Card(8, 'C'), new Card(8, 'S'));
        assertEquals("test #8 winner same value", "8 of S", d3.winner().toString());

        // winner returns a copy, in both cases
        Card w1 = d1.winner();
        w1.setValue(5);
        assertEquals("test #9 winner aliasing mine", "Q of S vs 7 of H", d1.toString());
        Card w2 = d2.winner();
        w2.setValue(5);
        assertEquals("test #10 winner aliasing theirs", "4 of C vs 10 of D", d2.toString());

        // swap
        Duel s = d1.swap();
        assertEquals("test #11 swap", "7 of H vs Q of S", s.toString());
        assertEquals("test #12 swap original", "Q of S vs 7 of H", d1.toString());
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
