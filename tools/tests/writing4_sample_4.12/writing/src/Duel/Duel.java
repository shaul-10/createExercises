/**
 * A duel between two cards: my card against their card.
 *
 * @author Course team
 * @version 4.12
 */
public class Duel {
    private Card _mine;
    private Card _theirs;

    /**
     * Creates a duel. The duel keeps copies of the cards.
     *
     * @param mine my card
     * @param theirs their card
     */
    public Duel(Card mine, Card theirs) {
        _mine = new Card(mine);
        _theirs = new Card(theirs);
    }

    /**
     * Returns a copy of my card.
     *
     * @return a copy of my card
     */
    public Card getMine() {
        return new Card(_mine);
    }

    /**
     * Returns a copy of their card.
     *
     * @return a copy of their card
     */
    public Card getTheirs() {
        return new Card(_theirs);
    }

    /**
     * Returns a copy of the winning card: the higher card, by the method higher of Card.
     * The duel itself does not change.
     *
     * @return a copy of the higher card (my card, if the cards are equal)
     */
    public Card winner() {
        if (_theirs.higher(_mine)) {
            return new Card(_theirs);
        }
        return new Card(_mine);
    }

    /**
     * Returns a new duel in which the two cards change places. This duel does not change.
     *
     * @return a new duel: their card against my card
     */
    public Duel swap() {
        return new Duel(_theirs, _mine);
    }

    /**
     * Returns the duel as text, for example Q of S vs 7 of H
     *
     * @return my card, vs, and their card
     */
    public String toString() {
        return _mine + " vs " + _theirs;
    }
}
