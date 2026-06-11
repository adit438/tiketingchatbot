import random
import datetime
import re
from FSM import (
    FSM, STATE_GREET, STATE_INFO_JADWAL, STATE_INFO_HARGA, STATE_START_BOOKING, 
    STATE_START_CEK, STATE_START_UBAH, STATE_START_HELP, STATE_FAREWELL, STATE_UNKNOWN,
    STATE_BOOKING_CHOOSE_MATCH, STATE_BOOKING_CHOOSE_SEAT, STATE_BOOKING_ASK_NAME, 
    STATE_BOOKING_ASK_EMAIL, STATE_BOOKING_CONFIRM, STATE_CHECK_TICKET_INPUT,
    STATE_UBAH_ASK_ID, STATE_UBAH_CHOOSE_FIELD, STATE_UBAH_NEW_MATCH, STATE_UBAH_NEW_SEAT, STATE_UBAH_CONFIRM,
    STATE_HELP_CHOOSE_CAT, STATE_HELP_ASK_EMAIL, STATE_HELP_ASK_DESC, STATE_HELP_CONFIRM
)

# --- MOCK DATABASE ---
MATCHES_DB = {
    "1": {"lawan": "Jepang", "tanggal": "15 Nov 2026, 19:00 WIB", "stadion": "SUGBK, Jakarta", "kompetisi": "Kualifikasi Piala Dunia 2026", "open_gate": "15:00 WIB", "info": "Wajib ID Garuda valid."},
    "2": {"lawan": "Arab Saudi", "tanggal": "19 Nov 2026, 19:00 WIB", "stadion": "SUGBK, Jakarta", "kompetisi": "Kualifikasi Piala Dunia 2026", "open_gate": "15:30 WIB", "info": "Datang lebih awal!"}
}
SEATS_DB = {
    "1": {"nama": "VIP Barat", "harga": "Rp 1.500.000", "benefit": "Akses VIP Lounge, Konsumsi Makanan & Minuman, Parkir Khusus, Pemandangan Terbaik 🌟"},
    "2": {"nama": "Kategori 1", "harga": "Rp 800.000", "benefit": "Posisi Tribun Bawah (Barat/Timur), Pemandangan Sangat Jelas ke Lapangan, Kursi Single Seat 💺"},
    "3": {"nama": "Kategori 2", "harga": "Rp 400.000", "benefit": "Posisi Tribun Belakang Gawang (Utara/Selatan), Zona Khusus Koreografi Suporter 🥁"},
    "4": {"nama": "Tribun Atas", "harga": "Rp 250.000", "benefit": "Akses Reguler, View Penuh Menyeluruh ke Lapangan dari Posisi Atas 🏟️"}
}
TICKETS_DB = {}
SESSIONS = {}

def get_or_create_session(user_id):
    if user_id not in SESSIONS: SESSIONS[user_id] = {"fsm": FSM(), "data": {}}
    return SESSIONS[user_id]

def reset_session(user_id):
    SESSIONS[user_id] = {"fsm": FSM(), "data": {}}

def generate_id(prefix):
    return f"{prefix}-{datetime.datetime.now().year}-{random.randint(10000, 99999)}"

def get_main_menu_text():
    return (
        "🦅 **Halo Sobat Garuda! Selamat datang di Pusat Layanan Tiket Timnas.**\n\n"
        "Silakan klik salah satu menu di bawah ini, atau kalau mau cepat bisa langsung ketik: \n"
        "*(Contoh: Beli tiket lawan jepang kategori 1 nama Adit email a@gmail.com)*"
    )

def process_message(user_id, message):
    session = get_or_create_session(user_id)
    fsm_bot = session["fsm"]
    current_state = fsm_bot.transition(message)
    user_text = message.lower().strip() 
    
    # =========================================================================
    # 1. MENU UTAMA & INFO
    # =========================================================================
    if current_state == STATE_GREET:
        session["data"] = {} 
        return get_main_menu_text()
        
    elif current_state == STATE_INFO_JADWAL:
        selected_match = next((v for k, v in MATCHES_DB.items() if v['lawan'].lower() in user_text or (v['lawan'] == "Arab Saudi" and "arab" in user_text)), None)
        if selected_match:
            return (f"🔎 **DETAIL LAGA: INDONESIA VS {selected_match['lawan'].upper()}**\n\n🏆 Kompetisi: {selected_match['kompetisi']}\n"
                    f"📅 Waktu: {selected_match['tanggal']}\n📍 Stadion: {selected_match['stadion']}\n🚪 Open Gate: {selected_match['open_gate']}\n"
                    f"📌 Info Penting: {selected_match['info']}\n\n💡 *Ketik 'Beli tiket' kalau mau amankan kursinya!*")
        res = "🗓️ **Ini dia jadwal terdekat Timnas kita:**\n\n"
        for _, val in MATCHES_DB.items(): res += f"⚽ **Indonesia vs {val['lawan']}**\n📍 {val['stadion']} | 📅 {val['tanggal']}\n\n"
        return res + "💡 *Coba ketik contoh: 'Jadwal Jepang' untuk lihat detail informasinya!*"
        
    elif current_state == STATE_INFO_HARGA:
        selected_seat = next((v for k, v in SEATS_DB.items() if v['nama'].lower() in user_text), None)
        if not selected_seat:
            if "vip" in user_text: selected_seat = SEATS_DB["1"]
            elif re.search(r'(kategori|ketegori|kat)\s*1', user_text): selected_seat = SEATS_DB["2"]
            elif re.search(r'(kategori|ketegori|kat)\s*2', user_text): selected_seat = SEATS_DB["3"]
            elif "atas" in user_text or "tribun" in user_text: selected_seat = SEATS_DB["4"]
        if selected_seat:
            return (f"✨ **DETAIL BENEFIT: {selected_seat['nama'].upper()}** ✨\n\n💵 Harga: {selected_seat['harga']}\n"
                    f"🎁 Benefit: {selected_seat['benefit']}\n\n💡 *Ketik 'Beli tiket' kalau udah yakin!*")
        res = "💺 **Daftar harga tiketnya segini Sob:**\n\n"
        for _, val in SEATS_DB.items(): res += f"▪️ {val['nama']}: **{val['harga']}**\n"
        return res + "\n💡 *Ketik nama kategorinya (contoh: 'VIP') untuk cek benefit yang didapat!*"
        
    elif current_state == STATE_FAREWELL:
        return "🦅 **Siap, sama-sama Sobat Garuda!**\nKalo ada butuh apa-apa lagi, ketik 'Menu' aja ya. #KitaGaruda 🇮🇩"
        
    elif current_state == STATE_UNKNOWN:
        return "😅 Waduh, Mimin Garuda agak kurang paham nih maksudnya. Coba ketik kata kunci yang lebih jelas, kayak **'Jadwal'**, **'Harga'**, atau **'Beli tiket'** ya."

    # =========================================================================
    # 2. ALUR SMART BOOKING (ONE-SHOT SLOT FILLING)
    # =========================================================================
    elif current_state == STATE_START_BOOKING:
        for k, v in MATCHES_DB.items():
            if v['lawan'].lower() in user_text or (v['lawan'] == "Arab Saudi" and "arab" in user_text):
                session["data"]["match"] = v; break
                
        if "vip" in user_text: session["data"]["seat"] = SEATS_DB["1"]
        elif re.search(r'(kategori|ketegori|kat)\s*1', user_text): session["data"]["seat"] = SEATS_DB["2"]
        elif re.search(r'(kategori|ketegori|kat)\s*2', user_text): session["data"]["seat"] = SEATS_DB["3"]
        elif "atas" in user_text or "tribun" in user_text: session["data"]["seat"] = SEATS_DB["4"]
        
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', user_text)
        if email_match: session["data"]["email"] = email_match.group(0)
            
        name_match = re.search(r'nama\s+(.*?)(?=\s+email|\s+kategori|\s+ketegori|\s+kat|\s+vip|\s+atas|$)', user_text)
        if name_match:
            raw_name = name_match.group(1).strip()
            if "@" not in raw_name and raw_name != "": 
                session["data"]["name"] = raw_name.upper()

        if "match" not in session["data"]:
            fsm_bot.state = STATE_BOOKING_CHOOSE_MATCH
            res = "🎫 **Asyik, mari kita amankan tiketnya!**\nBerikut laga yang tiketnya sudah siap dibeli. Ketik angka pertandingan atau nama lawannya:\n\n"
            for k, v in MATCHES_DB.items(): res += f"**{k}.** 🎟️ **Indonesia vs {v['lawan']}** (📅 {v['tanggal']})\n\n"
            return res + "💡 *(Kalo mau batal, ketik aja 'batal')*"
            
        elif "seat" not in session["data"]:
            fsm_bot.state = STATE_BOOKING_CHOOSE_SEAT
            res = f"✅ Pilihan mantap: **Lawan {session['data']['match']['lawan']}**!\n\n💺 Sekarang ketik angka tribun atau nama tribunnya:\n\n"
            for k, v in SEATS_DB.items(): res += f"**{k}.** {v['nama']} ({v['harga']})\n\n"
            return res
            
        elif "name" not in session["data"]:
            fsm_bot.state = STATE_BOOKING_ASK_NAME
            return "👤 Oke, sekarang ketik **Nama Lengkap** kamu sesuai KTP:"
            
        elif "email" not in session["data"]:
            fsm_bot.state = STATE_BOOKING_ASK_EMAIL
            return "📧 Lanjut, ketik **Alamat Email** kamu (pastikan aktif buat kirim e-ticket nanti):"
            
        else:
            fsm_bot.state = STATE_BOOKING_CONFIRM
            return (f"⚡ **Wuih mantap, datanya udah lengkap semua!** ⚡\nBantu Mimin cek lagi ya datanya:\n\n"
                    f"⚽ Laga: vs {session['data']['match']['lawan']}\n"
                    f"👤 Nama: {session['data']['name']}\n"
                    f"💺 Kursi: {session['data']['seat']['nama']}\n"
                    f"📧 Email: {session['data']['email']}\n\n"
                    f"Udah bener semua? (Ketik **Y** buat lanjut bayar / **N** buat batal)")

    # --- 3. ALUR PENGISIAN NORMAL: BOOKING ---
    elif current_state == STATE_BOOKING_CHOOSE_MATCH:
        selected_match = next((v for k, v in MATCHES_DB.items() if user_text == k or user_text in v['lawan'].lower() or (v['lawan'] == "Arab Saudi" and "arab" in user_text)), None)
        if selected_match:
            session["data"]["match"] = selected_match
            fsm_bot.state = STATE_BOOKING_CHOOSE_SEAT
            res = f"✅ Pilihan mantap: **Lawan {session['data']['match']['lawan']}**!\n\n💺 Sekarang ketik angka tribun atau nama tribunnya:\n\n"
            for k, v in SEATS_DB.items(): res += f"**{k}.** {v['nama']} ({v['harga']})\n\n"
            return res
        return "⚠️ Coba perhatikan lagi pilihannya Sob, ketik angkanya atau ketik nama lawannya (Contoh: 1 atau Jepang)."

    elif current_state == STATE_BOOKING_CHOOSE_SEAT:
        selected_seat = next((v for k, v in SEATS_DB.items() if user_text == k or user_text in v['nama'].lower()), None)
        if not selected_seat:
            if "vip" in user_text: selected_seat = SEATS_DB["1"]
            elif re.search(r'(kategori|ketegori|kat)\s*1', user_text): selected_seat = SEATS_DB["2"]
            elif re.search(r'(kategori|ketegori|kat)\s*2', user_text): selected_seat = SEATS_DB["3"]
            elif "atas" in user_text or "tribun" in user_text: selected_seat = SEATS_DB["4"]
            
        if selected_seat:
            session["data"]["seat"] = selected_seat
            fsm_bot.state = STATE_BOOKING_ASK_NAME
            return "👤 Oke, sekarang ketik **Nama Lengkap** kamu sesuai KTP:"
        return "⚠️ Pilihan kursinya nggak ketemu nih. Ketik angka atau nama kategorinya dengan benar ya (Contoh: 1 atau VIP Barat)."

    elif current_state == STATE_BOOKING_ASK_NAME:
        session["data"]["name"] = message.upper()
        fsm_bot.state = STATE_BOOKING_ASK_EMAIL
        return "📧 Lanjut, ketik **Alamat Email** kamu (pastikan aktif buat kirim e-ticket nanti):"

    elif current_state == STATE_BOOKING_ASK_EMAIL:
        if "@" not in message or "." not in message: return "⚠️ Format emailnya kayaknya salah deh. Coba ketik yang bener ya (contoh: email@gmail.com)."
        session["data"]["email"] = message
        fsm_bot.state = STATE_BOOKING_CONFIRM
        return (f"📊 **Bantu Mimin cek lagi ya datanya:**\n\n⚽ Laga: vs {session['data']['match']['lawan']}\n"
                f"👤 Nama: {session['data']['name']}\n💺 Kursi: {session['data']['seat']['nama']}\n\n"
                f"Udah bener semua? (Ketik **Y** buat lanjut bayar / **N** buat batal)")

    elif current_state == STATE_BOOKING_CONFIRM:
        if user_text in ['y', 'ya', 'benar', 'udah', 'oke']:
            b_id = generate_id("GRD")
            TICKETS_DB[b_id] = {
                "type": "Booking", "match": session['data']['match']['lawan'], "match_date": session['data']['match']['tanggal'],
                "stadium": session['data']['match']['stadion'], "name": session['data']['name'], 
                "seat": session['data']['seat']['nama'], "seat_no": f"Blok {random.choice(['A', 'B', 'C', 'D'])} - No. {random.randint(1, 50)}",
                "price": session['data']['seat']['harga'], "status": "BELUM DIBAYAR ⏳"
            }
            reset_session(user_id)
            return (f"✅ **BOOKING BERHASIL DIAMANKAN!**\n\nBooking ID kamu: `{b_id}`\n"
                    f"💳 Silakan selesaikan pembayaran agar status berubah menjadi Lunas.\n\n" + get_main_menu_text())
        elif user_text in ['n', 'tidak', 'batal', 'enggak']:
            reset_session(user_id)
            return "❌ Oke siap, booking dibatalkan ya.\n\n" + get_main_menu_text()
        return "⚠️ Cukup jawab pakai ketikan **Y** atau **N** ya Sob."

    # --- 4 & 5. ALUR CEK & UBAH TIKET ---
    elif current_state == STATE_START_CEK:
        fsm_bot.state = STATE_CHECK_TICKET_INPUT
        return "🔍 Boleh dibantu ketik **Booking ID / Nomor Tiket Pelaporan** kamu? (Contoh: GRD-... / HLP-...):"

    elif current_state == STATE_CHECK_TICKET_INPUT:
        t_id = message.upper()
        if t_id in TICKETS_DB:
            info = TICKETS_DB[t_id]
            if info["type"] == "Booking":
                # TAMPILAN KHUSUS GRD (STRUK)
                res = (f"```text\n=========================================\n🧾       NOTA RESERVASI GARUDA ID        \n=========================================\n"
                       f" ID Booking    : {t_id}\n Atas Nama     : {info['name']}\n-----------------------------------------\n"
                       f" Pertandingan  : Indonesia vs {info['match']}\n Waktu Laga    : {info['match_date']}\n Stadion       : {info['stadium']}\n-----------------------------------------\n"
                       f" Kategori Kursi: {info['seat']}\n Nomor Kursi   : {info['seat_no']}\n Total Harga   : {info['price']}\n-----------------------------------------\n"
                       f" STATUS BAYAR  : {info['status']}\n=========================================\n```\n\n")
            else:
                # TAMPILAN KHUSUS HLP (MARKDOWN CARD)
                res = (
                    f"🛠️ **STATUS LAPORAN BANTUAN (HELPDESK)**\n"
                    f"---\n"
                    f"> 🎫 **ID Laporan:** `{t_id}`\n"
                    f"> 📧 **Email:** {info['email']}\n"
                    f"> 📑 **Kategori:** {info['category']}\n\n"
                    f"📝 **Detail Kendala:**\n"
                    f"_{info['desc']}_\n\n"
                    f"📌 **Status Saat Ini:** **{info['status']}**\n"
                    f"---\n\n"
                )
        else: res = f"❌ Maaf Sob, ID **{t_id}** nggak ketemu di sistem Mimin.\n\n"
        reset_session(user_id); return res + get_main_menu_text()

    elif current_state == STATE_START_UBAH:
        fsm_bot.state = STATE_UBAH_ASK_ID
        return "✏️ **UBAH JADWAL / KURSI**\nBoleh dibantu ketik **Booking ID** kamu yang mau diubah?"
        
    elif current_state == STATE_UBAH_ASK_ID:
        t_id = message.upper()
        if t_id in TICKETS_DB and TICKETS_DB[t_id]["type"] == "Booking":
            session["data"]["edit_id"] = t_id
            fsm_bot.state = STATE_UBAH_CHOOSE_FIELD
            return (f"🔍 **Sip, tiket ketemu!**\nNama: {TICKETS_DB[t_id]['name']}\nLaga: vs {TICKETS_DB[t_id]['match']}\n\n"
                    f"Apa yang mau diganti?\n**1.** Ganti Jadwal/Lawan\n**2.** Ganti Kategori Kursi\n*(Ketik 1/Jadwal atau 2/Kursi)*")
        reset_session(user_id); return f"❌ Maaf, ID **{t_id}** nggak ketemu atau bukan tiket pertandingan.\n\n" + get_main_menu_text()

    elif current_state == STATE_UBAH_CHOOSE_FIELD:
        if user_text in ["1", "jadwal", "lawan"]:
            session["data"]["edit_field"] = "match"
            fsm_bot.state = STATE_UBAH_NEW_MATCH
            res = "⚽ **Pilih jadwal/lawan baru:**\n\n"
            for k, v in MATCHES_DB.items(): res += f"**{k}.** Indonesia vs {v['lawan']}\n\n"
            return res
        elif user_text in ["2", "kursi", "kategori"]:
            session["data"]["edit_field"] = "seat"
            fsm_bot.state = STATE_UBAH_NEW_SEAT
            res = "💺 **Pilih kursi baru:**\n\n"
            for k, v in SEATS_DB.items(): res += f"**{k}.** {v['nama']} ({v['harga']})\n\n"
            return res
        return "⚠️ Ketik angka 1 atau 2, atau nama bagian yang mau diubah ya Sob."

    elif current_state == STATE_UBAH_NEW_MATCH:
        match = next((v for k, v in MATCHES_DB.items() if user_text == k or v['lawan'].lower() in user_text or (v['lawan'] == "Arab Saudi" and "arab" in user_text)), None)
        if match:
            session["data"].update({"new_lawan": match["lawan"], "new_date": match["tanggal"], "new_stadium": match["stadion"]})
            fsm_bot.state = STATE_UBAH_CONFIRM
            return f"Yakin mau pindah jadwal jadi lawan **{session['data']['new_lawan']}**? (Y/N)"
        return "⚠️ Pilihan lawannya nggak ketemu, coba periksa ketikanmu lagi ya."

    elif current_state == STATE_UBAH_NEW_SEAT:
        seat = next((v for k, v in SEATS_DB.items() if user_text == k or v['nama'].lower() in user_text), None)
        if not seat:
            if "vip" in user_text: seat = SEATS_DB["1"]
            elif re.search(r'(kategori|ketegori|kat)\s*1', user_text): seat = SEATS_DB["2"]
            elif re.search(r'(kategori|ketegori|kat)\s*2', user_text): seat = SEATS_DB["3"]
            elif "atas" in user_text or "tribun" in user_text: seat = SEATS_DB["4"]
            
        if seat:
            session["data"].update({"new_val": seat["nama"], "new_price": seat["harga"]})
            fsm_bot.state = STATE_UBAH_CONFIRM
            return f"Yakin mau pindah kursi ke **{session['data']['new_val']}**? (Y/N)"
        return "⚠️ Pilihan kursinya nggak ketemu, coba periksa ketikanmu lagi ya."

    elif current_state == STATE_UBAH_CONFIRM:
        if user_text in ['y', 'ya', 'oke']:
            t_id = session["data"]["edit_id"]
            if session["data"]["edit_field"] == "match":
                TICKETS_DB[t_id].update({"match": session["data"]["new_lawan"], "match_date": session["data"]["new_date"], "stadium": session["data"]["new_stadium"]})
            else:
                TICKETS_DB[t_id].update({"seat": session["data"]["new_val"], "price": session["data"]["new_price"], "seat_no": f"Blok {random.choice(['A', 'B', 'C', 'D'])} - No. {random.randint(1, 50)}"})
            reset_session(user_id); return f"✅ **Mantap! Data tiket berhasil diubah.**\nCek lagi status terbarunya di menu Cek Tiket ya.\n\n" + get_main_menu_text()
        elif user_text in ['n', 'tidak', 'batal']:
            reset_session(user_id); return "❌ Proses ubah tiket dibatalkan.\n\n" + get_main_menu_text()
        return "⚠️ Jawab dengan Y atau N aja ya."

    # --- 6. ALUR HELPDESK ---
    elif current_state == STATE_START_HELP:
        fsm_bot.state = STATE_HELP_CHOOSE_CAT
        return ("🛠️ **Tenang, Mimin siap bantu!**\nBoleh pilih angkanya atau ceritain dikit kendalanya terkait apa:\n"
                "**1.** 👤 Masalah Garuda ID (Login/Verifikasi Wajah)\n**2.** 🎫 E-Ticket Belum Masuk\n**3.** 💳 Kendala Pembayaran (QRIS/VA)\n**4.** ❓ Lainnya")

    elif current_state == STATE_HELP_CHOOSE_CAT:
        cat = "Masalah Garuda ID" if "1" in user_text or "id" in user_text or "wajah" in user_text else "E-Ticket" if "2" in user_text or "tiket" in user_text else "Pembayaran" if "3" in user_text or "bayar" in user_text else "Lainnya" if "4" in user_text or "lain" in user_text else None
        if cat:
            session["data"]["cat"] = cat
            fsm_bot.state = STATE_HELP_ASK_EMAIL
            return f"📧 **Sip, Mimin catat kategorinya ({cat}).**\nSekarang boleh ketik **Alamat Email** yang kamu pakai di akun Garuda ID?"
        return "⚠️ Agak bingung nih Mimin. Coba ketik angkanya aja ya (Contoh: 1, 2, atau 3)."

    elif current_state == STATE_HELP_ASK_EMAIL:
        if "@" not in message or "." not in message: return "⚠️ Wah format emailnya kurang tepat. Coba periksa lagi ya (contoh: email@gmail.com)."
        session["data"]["email"] = message
        fsm_bot.state = STATE_HELP_ASK_DESC
        return "📝 **Email tersimpan!**\nNah, sekarang ceritain dong kronologi detail kendalanya biar tim teknis Mimin gampang ngeceknya:"

    elif current_state == STATE_HELP_ASK_DESC:
        session["data"]["desc"] = message
        fsm_bot.state = STATE_HELP_CONFIRM
        return (f"📊 **Ringkasan Laporan Bantuanmu:**\n\n▪️ **Kategori:** {session['data']['cat']}\n▪️ **Detail:** {session['data']['desc']}\n\n"
                f"Udah pas belum penjelasannya? (Ketik **Y** buat kirim / **N** buat batal)")

    elif current_state == STATE_HELP_CONFIRM:
        if user_text in ['y', 'ya', 'oke', 'boleh', 'kirim']:
            h_id = generate_id("HLP")
            TICKETS_DB[h_id] = {"type": "Helpdesk", "category": session['data']['cat'], "email": session['data']['email'], "desc": session['data']['desc'], "status": "Sedang Ditangani Teknisi 🛠️"}
            reset_session(user_id)
            return (f"✅ **Sip, laporan udah meluncur ke tim teknis!**\n\nNomor Tiket Bantuanmu: `{h_id}`\n"
                    f"*(Simpan nomor ini buat ngecek update statusnya di menu 'Cek Status' ya)*\n\n" + get_main_menu_text())
        elif user_text in ['n', 'tidak', 'batal']:
            reset_session(user_id); return "❌ Oke, laporannya Mimin batalkan ya.\n\n" + get_main_menu_text()
        return "⚠️ Cukup jawab pakai ketikan **Y** atau **N** ya Sob."