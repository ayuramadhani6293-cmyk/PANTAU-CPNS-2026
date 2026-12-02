import json
import requests
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
waktu_sekarang = datetime.now(WIB).strftime("%d %B %Y, %H:%M WIB")

def perbarui_data():
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            data_lama = json.load(f)
    except FileNotFoundError:
        data_lama = {"formasi": []}

    daftar_formasi = data_lama.get("formasi", [])

    api_url = "https://bkn.go.id"
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Origin": "https://bkn.go.id",
        "Referer": "https://bkn.go.id/"
    }

    try:
        res = requests.get(api_url, params={"kode_ref_pend": "4400205", "offset": 0}, headers=headers, timeout=20)
        if res.status_code == 200:
            hasil_api = res.json().get("data", {}).get("data", [])
            
            kunci_lama = {f"{item['jabatan']}-{item['instansi']}" for item in daftar_formasi}

            for row in hasil_api:
                kunci = f"{row.get('jabatan_nm')}-{row.get('ins_nm')}"
                if kunci not in kunci_lama:
                    daftar_formasi.append({
                        "jabatan": row.get("jabatan_nm", "Jabatan Teknis"),
                        "instansi": row.get("ins_nm", "Instansi Pemerintah"),
                        "jenjang": "D-III",
                        "jurusan": row.get("pendidikan_nm", "D-III Teknik Sipil"),
                        "kuota": row.get("jumlah_formasi", 1),
                        "gaji": f"Rp {row.get('gaji_min', '2.500.000')} – Rp {row.get('gaji_max', '6.500.000')}",
                        "link": "https://bkn.go.id"
                    })

    except Exception as e:
        print(f"Info koneksi API: {e}")

    data_terbaru = {
        "last_updated": waktu_sekarang,
        "formasi": daftar_formasi
    }
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data_terbaru, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    perbarui_data()
