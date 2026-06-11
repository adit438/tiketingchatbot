import re

# ── STATES UMUM & INTENT ─────────────────────────────────────────────────────
STATE_GREET         = "GREET"
STATE_INFO_JADWAL   = "INFO_JADWAL"
STATE_INFO_HARGA    = "INFO_HARGA"
STATE_START_BOOKING = "START_BOOKING"
STATE_START_CEK     = "START_CEK"
STATE_START_UBAH    = "START_UBAH" 
STATE_START_HELP    = "START_HELP"
STATE_FAREWELL      = "FAREWELL"
STATE_UNKNOWN       = "UNKNOWN"

# ── STATES SEQUENTIAL (Untuk Alur Pengisian Form) ─────────────────────────────
STATE_BOOKING_CHOOSE_MATCH = "BOOKING_CHOOSE_MATCH"
STATE_BOOKING_CHOOSE_SEAT  = "BOOKING_CHOOSE_SEAT"
STATE_BOOKING_ASK_NAME     = "BOOKING_ASK_NAME"
STATE_BOOKING_ASK_EMAIL    = "BOOKING_ASK_EMAIL"
STATE_BOOKING_CONFIRM      = "BOOKING_CONFIRM"

STATE_CHECK_TICKET_INPUT   = "CHECK_TICKET_INPUT"

STATE_UBAH_ASK_ID          = "UBAH_ASK_ID"
STATE_UBAH_CHOOSE_FIELD    = "UBAH_CHOOSE_FIELD"
STATE_UBAH_NEW_MATCH       = "UBAH_NEW_MATCH"
STATE_UBAH_NEW_SEAT        = "UBAH_NEW_SEAT"
STATE_UBAH_CONFIRM         = "UBAH_CONFIRM"

STATE_HELP_CHOOSE_CAT      = "HELP_CHOOSE_CAT"
STATE_HELP_ASK_EMAIL       = "HELP_ASK_EMAIL"
STATE_HELP_ASK_DESC        = "HELP_ASK_DESC"
STATE_HELP_CONFIRM         = "HELP_CONFIRM"

# ── POLA REGEX ───────────────────────────────────────────────────────────────
PATTERNS = [
    (STATE_GREET,         r"\b(halo|hai|hi|hello|selamat|pagi|siang|sore|malam|mulai|start|menu|batal|kembali|awal|p|oy|min|admin)\b"),
    (STATE_START_BOOKING, r"\b(beli|pesan|booking|order|mau nonton|pesen|beli tiket|karcis|checkout|amankan|war tiket|tiketnya)\b"),
    (STATE_START_CEK,     r"\b(cek|status|lacak|kode booking|booking id|tiket saya|grd-id|tiket ku|lihat tiket|udah masuk|belum masuk)\b"),
    (STATE_START_UBAH,    r"\b(ubah|ganti|tukar|reschedule|ganti jadwal|ubah jadwal|ganti kursi|ubah tiket|pindah kursi)\b"), 
    (STATE_START_HELP,    r"\b(bantuan|tolong|error|gagal|kendala|masalah|refund|qris|va|garuda id|verifikasi|login|wajah|cs|helpdesk|komplain|nanya|tanya|bug)\b"),
    (STATE_INFO_JADWAL,   r"\b(jadwal|kapan|tanggal|jam|lawan|pertandingan|tanding|hari apa|mainnya|kick off|kickoff|jepang|arab|saudi)\b"),
    (STATE_INFO_HARGA,    r"\b(harga|kategori|kursi|tribun|vip|berapa|benefit|pricelist|seat|biaya|cat)\b"),
    (STATE_FAREWELL,      r"\b(bye|dadah|keluar|selesai|terima kasih|makasih|sampai jumpa|oke|ok|sip|siap|baik|mantap|tq|thx|thanks)\b"),
]

def detect_intent(text: str) -> str:
    text = text.lower()
    for state, pattern in PATTERNS:
        if re.search(pattern, text):
            return state
    return STATE_UNKNOWN

class FSM:
    def __init__(self):
        self.state = STATE_GREET

    def transition(self, user_input: str) -> str:
        sequential_states = [
            STATE_BOOKING_CHOOSE_MATCH, STATE_BOOKING_CHOOSE_SEAT, 
            STATE_BOOKING_ASK_NAME, STATE_BOOKING_ASK_EMAIL, STATE_BOOKING_CONFIRM,
            STATE_CHECK_TICKET_INPUT, 
            STATE_UBAH_ASK_ID, STATE_UBAH_CHOOSE_FIELD, STATE_UBAH_NEW_MATCH, STATE_UBAH_NEW_SEAT, STATE_UBAH_CONFIRM, 
            STATE_HELP_CHOOSE_CAT, STATE_HELP_ASK_EMAIL, STATE_HELP_ASK_DESC, STATE_HELP_CONFIRM
        ]
        
        # Override jika user ingin batal saat mengisi form
        if re.search(r"\b(batal|menu|kembali|udah|cancel)\b", user_input.lower()):
            self.state = STATE_GREET
            return self.state
            
        if self.state in sequential_states:
            return self.state

        self.state = detect_intent(user_input)
        return self.state