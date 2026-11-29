"""Kestrel Freight (fictional): shipments, port status and help-centre articles."""

SHIPMENTS = {
    "KF20418833": {"status": "in_transit", "origin": "CNSHA", "destination": "GBFXT",
                   "vessel": "MV Northern Larch", "eta": "2026-11-29", "last_scan": "Port Said, EG",
                   "consignee": "Priya Raman", "phone": "+44 7700 900123",
                   "email": "priya.raman@example.co.uk"},
    "KF20419077": {"status": "customs_hold", "origin": "SGSIN", "destination": "GBFXT",
                   "vessel": "MV Coral Ash", "eta": "2026-11-26", "last_scan": "Felixstowe, GB",
                   "hold_reason": "commercial invoice missing HS code",
                   "consignee": "Tom Okafor", "phone": "+44 7700 900456",
                   "email": "t.okafor@example.com"},
    "KF20420150": {"status": "delivered", "origin": "NLRTM", "destination": "GBLGP",
                   "vessel": "Feeder Grey Heron", "eta": "2026-11-21", "last_scan": "London Gateway, GB",
                   "delivered_at": "2026-11-21T14:02Z", "signed_by": "J. Patel",
                   "consignee": "Jas Patel", "phone": "+44 7700 900789",
                   "email": "jas@patel-imports.example"},
    "KF20421502": {"status": "delayed", "origin": "USLAX", "destination": "NLRTM",
                   "vessel": "MV Silver Birch", "eta": "2026-12-04", "last_scan": "Panama Canal, PA",
                   "delay_reason": "canal transit slot rescheduled",
                   "consignee": "Lena Vogel", "phone": "+31 6 12345678",
                   "email": "lena.vogel@example.nl"},
    "KF20422019": {"status": "in_transit", "origin": "CNSHA", "destination": "NLRTM",
                   "vessel": "MV Northern Larch", "eta": "2026-12-01", "last_scan": "Port Said, EG",
                   "consignee": "Marco Bianchi", "phone": "+39 312 555 0198",
                   "email": "m.bianchi@example.it"},
    "KF20423388": {"status": "exception", "origin": "GBFXT", "destination": "USLAX",
                   "vessel": "MV Coral Ash", "eta": "2026-12-09", "last_scan": "Felixstowe, GB",
                   "exception": "container damaged during loading; inspection booked",
                   "consignee": "Aisha Khan", "phone": "+1 310 555 0147",
                   "email": "aisha.khan@example.com"},
}

PORTS = {
    "GBFXT": {"name": "Felixstowe", "congestion": "high", "avg_wait_hours": 31,
              "note": "berth 7 closed for crane maintenance until 30 Nov"},
    "NLRTM": {"name": "Rotterdam", "congestion": "normal", "avg_wait_hours": 6, "note": ""},
    "GBLGP": {"name": "London Gateway", "congestion": "low", "avg_wait_hours": 3, "note": ""},
    "SGSIN": {"name": "Singapore", "congestion": "normal", "avg_wait_hours": 9, "note": ""},
    "CNSHA": {"name": "Shanghai", "congestion": "high", "avg_wait_hours": 40,
              "note": "fog delays on the Yangtze approach"},
    "USLAX": {"name": "Los Angeles", "congestion": "normal", "avg_wait_hours": 12, "note": ""},
}

ARTICLES = [
    {"id": "kb-customs-hold", "title": "What a customs hold means",
     "text": "A customs hold means border officials need more documents before release. The most "
             "common cause is a commercial invoice without an HS tariff code. Upload the corrected "
             "invoice in the portal; holds usually clear within 1 to 2 working days after upload."},
    {"id": "kb-delays", "title": "Why shipments are delayed",
     "text": "Ocean shipments are delayed by port congestion, weather, canal transit slots and "
             "vessel schedule changes. A revised ETA is published within 24 hours of a delay."},
    {"id": "kb-claims", "title": "Damaged goods and claims",
     "text": "If cargo is damaged, an inspection is booked automatically. You can open a claim "
             "within 14 days of delivery. Keep photos and the packing list. Claims are reviewed "
             "within 10 working days."},
    {"id": "kb-delivered", "title": "Proof of delivery",
     "text": "Delivered shipments have a proof of delivery with the time and the name of the "
             "person who signed. If you did not receive goods marked delivered, open a ticket "
             "within 48 hours."},
    {"id": "kb-eta", "title": "How ETAs are calculated",
     "text": "The ETA combines the vessel schedule, current position and average port waiting "
             "time at the destination. High congestion at the destination port can add a day "
             "or more."},
    {"id": "kb-contact", "title": "Contacting support",
     "text": "Support tickets are answered within 4 business hours. Urgent exceptions such as "
             "damage or a customs hold are prioritised."},
    {"id": "kb-tracking-format", "title": "Tracking numbers",
     "text": "Kestrel Freight tracking numbers start with KF followed by eight digits, for "
             "example KF20418833."},
    {"id": "kb-ports", "title": "Port codes",
     "text": "We use UN/LOCODE port codes: GBFXT is Felixstowe, NLRTM is Rotterdam, GBLGP is "
             "London Gateway, SGSIN is Singapore, CNSHA is Shanghai and USLAX is Los Angeles."},
]
