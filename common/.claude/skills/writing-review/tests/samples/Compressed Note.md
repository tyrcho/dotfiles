Readers: contributors who maintain the deck importer.

## Import errors

Change the deck import error message format before the next release. The card the parser reads last sets the deck name. The parser wants a name on both faces of a card.

The importer, when a deck holds split cards and the file comes from the phone, stops. Ticket each failure.

The importer returns an empty list when the file has no cards. Each fix needs a pull request review.
