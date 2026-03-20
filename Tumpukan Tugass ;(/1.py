import zipfile
import os

# Nama file yang ingin kamu bongkar (Ganti jika perlu)
target_zip = 'Tugas1.zip' 

def auto_unzip(file_path):
    current_file = file_path
    while True:
        if not zipfile.is_zipfile(current_file):
            print(f"Selesai! File terakhir '{current_file}' bukan file ZIP.")
            break
            
        with zipfile.ZipFile(current_file, 'r') as z:
            isi_file = z.namelist()
            print(f"Membuka {current_file}... berisi: {isi_file}")
            
            # Ekstrak semua isinya ke folder saat ini
            z.extractall()
            
            # Cek apakah ada file .txt (kemungkinan Flag)
            txt_files = [f for f in isi_file if f.endswith('.txt')]
            if txt_files:
                print(f"\n[!] FLAG MUNGKIN DITEMUKAN: {txt_files[0]}")
                # Langsung baca isinya
                with open(txt_files[0], 'r') as f:
                    print(f"ISI FILE: {f.read()}")
                break

            # Cari ZIP selanjutnya untuk iterasi berikutnya
            next_zips = [f for f in isi_file if f.endswith('.zip')]
            if next_zips:
                current_file = next_zips[0]
            else:
                print("Tidak ada file ZIP lagi di dalam.")
                break

if __name__ == "__main__":
    auto_unzip(target_zip)