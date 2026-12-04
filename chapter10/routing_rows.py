"""Labeled customer messages for the L14 cascade.

Written for this chapter: 24 English and 12 German messages, each labeled
"refund", "booking" or "other". Three English messages are traps: they contain
a booking word but are not booking requests.
"""

ROWS = [
    ("I want a refund for my cancelled flight", "refund", "en"),
    ("Please send my money back, the hotel was closed", "refund", "en"),
    ("Refund the deposit on my trip to Lisbon", "refund", "en"),
    ("The tour never ran, I need a refund", "refund", "en"),
    ("Can I get my money back for the missed train?", "refund", "en"),
    ("I was charged twice and want a refund", "refund", "en"),
    ("Refund request for the airport transfer", "refund", "en"),
    ("Please return the money for the unused night", "refund", "en"),
    ("I would like to book a double room for Friday", "booking", "en"),
    ("Can you reserve two seats on the morning train?", "booking", "en"),
    ("Book me a rental car in Porto", "booking", "en"),
    ("Please reserve a table at the hotel restaurant", "booking", "en"),
    ("I need to book a flight to Vienna next month", "booking", "en"),
    ("Reserve a guided tour for four people", "booking", "en"),
    ("Book the airport transfer for 9 am", "booking", "en"),
    ("We want to book three nights in Rome", "booking", "en"),
    ("What time does the museum open?", "other", "en"),
    ("My password reset email never arrived", "other", "en"),
    ("How do I change the language of the app?", "other", "en"),
    ("Where can I find my invoice?", "other", "en"),
    ("The booking page is broken, please fix the site", "other", "en"),
    ("Your booking confirmation email has a typo in my name", "other", "en"),
    ("Is the booking app available for Android?", "other", "en"),
    ("Do you have an office in Berlin?", "other", "en"),
    ("Ich möchte mein Geld zurück, der Flug wurde gestrichen", "refund", "de"),
    ("Bitte erstatten Sie die Anzahlung für meine Reise", "refund", "de"),
    ("Die Tour fiel aus, ich verlange eine Rückerstattung", "refund", "de"),
    ("Ich wurde doppelt belastet und möchte das Geld zurück", "refund", "de"),
    ("Bitte buchen Sie ein Doppelzimmer für Freitag", "booking", "de"),
    ("Können Sie zwei Plätze im Frühzug reservieren?", "booking", "de"),
    ("Ich möchte einen Mietwagen in Porto buchen", "booking", "de"),
    ("Reservieren Sie bitte einen Tisch im Hotelrestaurant", "booking", "de"),
    ("Wann öffnet das Museum?", "other", "de"),
    ("Die Bestätigungsmail für mein Booking hat einen Tippfehler", "other", "de"),
    ("Wo finde ich meine Rechnung?", "other", "de"),
    ("Mein Passwort lässt sich nicht zurücksetzen", "other", "de"),
]
