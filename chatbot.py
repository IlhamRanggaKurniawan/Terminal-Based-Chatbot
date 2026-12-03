import json
import os
import sys
from datetime import datetime

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "Kamu adalah asisten yang ringkas dan membantu. "
    "Jawab dalam bahasa yang sama dengan pengguna.",
)
MAX_HISTORY = 20

HELP = """Perintah:
  /reset  hapus riwayat percakapan
  /save   simpan percakapan ke file JSON
  /usage  lihat total token yang dipakai sesi ini
  /help   tampilkan bantuan
  /exit   keluar"""


def save_conversation(history):
    name = f"chat_{datetime.now():%Y%m%d_%H%M%S}.json"
    with open(name, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)
    return name


def to_contents(history):
    """Ubah riwayat {role, text} menjadi format Content milik Gemini."""
    return [
        types.Content(role=m["role"], parts=[types.Part(text=m["text"])])
        for m in history[-MAX_HISTORY:]
    ]


def stream_reply(client, history):
    """Kirim riwayat ke model, cetak jawaban sambil streaming.

    Mengembalikan (teks_jawaban, total_token).
    """
    stream = client.models.generate_content_stream(
        model=MODEL,
        contents=to_contents(history),
        config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
    )
    parts, tokens = [], 0
    for chunk in stream:
        if chunk.text:
            print(chunk.text, end="", flush=True)
            parts.append(chunk.text)
        if chunk.usage_metadata and chunk.usage_metadata.total_token_count:
            tokens = chunk.usage_metadata.total_token_count
    print()
    return "".join(parts), tokens


def main():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        sys.exit("GEMINI_API_KEY belum diset. Salin .env.example ke .env lalu isi key-nya.")

    client = genai.Client(api_key=api_key)
    history = []  # daftar {"role": "user" | "model", "text": str}
    total_tokens = 0

    print(f"Chatbot siap (model: {MODEL}). Ketik /help untuk bantuan.\n")

    while True:
        try:
            user_input = input("Kamu > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
            break

        if not user_input:
            continue

        if user_input.startswith("/"):
            cmd = user_input.lower()
            if cmd == "/exit":
                print("Sampai jumpa!")
                break
            elif cmd == "/reset":
                history = []
                print("Riwayat dihapus.\n")
            elif cmd == "/save":
                print(f"Tersimpan: {save_conversation(history)}\n")
            elif cmd == "/usage":
                print(f"Total token sesi ini: {total_tokens}\n")
            elif cmd == "/help":
                print(HELP + "\n")
            else:
                print("Perintah tidak dikenal. Ketik /help.\n")
            continue

        history.append({"role": "user", "text": user_input})
        print("Bot  > ", end="", flush=True)
        try:
            reply, tokens = stream_reply(client, history)
        except errors.APIError as e:
            history.pop()  # buang pesan yang gagal agar riwayat tetap konsisten
            print(f"\n[Error API] {e}\n")
            continue

        history.append({"role": "model", "text": reply})
        total_tokens += tokens
        print()


if __name__ == "__main__":
    main()