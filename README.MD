# Terminal Chatbot (Gemini)

Chatbot berbasis terminal yang memakai Google Gemini API (Python, SDK `google-genai`).

## Fitur
- Jawaban streaming (muncul bertahap)
- Riwayat percakapan, dibatasi 20 pesan terakhir agar token tidak membengkak
- Perintah: `/reset`, `/save`, `/usage`, `/help`, `/exit`
- Model dan system prompt diatur lewat `.env`
- Penanganan error API tanpa merusak riwayat

## Menjalankan
API key dibuat di Google AI Studio (aistudio.google.com).

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # lalu isi GEMINI_API_KEY
python chatbot.py
```

## Keterbatasan
- Tidak ada memori jangka panjang; konteks hanya 20 pesan terakhir.
- Pemangkasan riwayat berdasarkan jumlah pesan, bukan jumlah token.
- Free tier punya batas rate; kalau kena limit, bot menampilkan error API.