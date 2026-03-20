import zipfile
import os

# Nama file awal
target_zip = 'Tugas2.zip' 

def deep_diver(zip_name):
    current_zip = zip_name
    count = 0
    
    print(f"[*] Memulai operasi pada {zip_name}...")

    while True:
        if not zipfile.is_zipfile(current_zip):
            print(f"\n[!] Berhenti. '{current_zip}' bukan file ZIP.")
            break
            
        with zipfile.ZipFile(current_zip, 'r') as z:
            files = z.namelist()
            # Ekstrak semua file di lapisan ini
            z.extractall()
            
            # Cari file ZIP berikutnya (misal: layer_998.zip)
            next_zip = [f for f in files if f.endswith('.zip')]
            
            # Cari file TXT yang isinya mungkin flag
            # (Kita akan scan semua file .txt yang baru saja diekstrak)
            txt_files = [f for f in files if f.endswith('.txt')]
            for txt in txt_files:
                try:
                    with open(txt, 'r') as f:
                        isi = f.read().strip()
                        # Biasanya flag punya format unik seperti 'flag{...}' atau 'CTF{...}'
                        # Jika isinya bukan cuma angka/sampah random, kita print
                        if "flag" in isi.lower() or "{" in isi:
                            print(f"\n[!!!] FLAG DITEMUKAN di {txt}: {isi}")
                except:
                    pass

            if next_zip:
                # Hapus file zip lama agar folder tidak penuh (opsional)
                if current_zip != zip_name: # Jangan hapus file asli Tugas2.zip
                    os.remove(current_zip)
                
                current_zip = next_zip[0]
                count += 1
                if count % 50 == 0: # Update status setiap 50 lapisan
                    print(f"[>] Sudah melewati {count} lapisan...")
            else:
                print("\n[?] Tidak ada file ZIP lagi di lapisan terdalam.")
                break

if __name__ == "__main__":
    deep_diver(target_zip)
    input("\nSelesai! Tekan Enter untuk menutup...")